"""Convert a pinned WSD checkpoint to a single-session CPU graph.

Called after SHA-256 verification by the installer or the teacher audit. The graph takes
one unpadded sequence plus rotary tables and a local attention mask. Only the
masked position goes through the classifier. No PyTorch or remote model code.
"""

import json
import sys
from pathlib import Path


def convert(f=Path("model.safetensors"), output=Path("sense.onnx"), *, teacher=False):
    import numpy as np
    from onnx import TensorProto as T
    from onnx import helper as h
    from onnx import numpy_helper, save

    layers, heads = (28, 16) if teacher else (22, 12)
    with f.open("rb") as fh:
        header = json.loads(fh.read(int.from_bytes(fh.read(8), "little")))
        offset = fh.tell()

    def read(name):
        x = header[name]
        assert x["dtype"] == "BF16"
        a = np.memmap(
            f, dtype="<u2", offset=offset + x["data_offsets"][0], mode="r", shape=tuple(x["shape"])
        )
        return (a.astype(np.uint32) << 16).view(np.float32)

    nodes = []
    constants = []

    def data(a):
        name = "c" + str(len(constants))
        constants.append(numpy_helper.from_array(np.asarray(a), name))
        return name

    def op(kind, *args, n=1, **attrs):
        names = [f"v{len(nodes)}_{i}" for i in range(n)]
        nodes.append(h.make_node(kind, args, names, **attrs))
        return names[0] if n == 1 else names

    def norm(x, name):
        return op("LayerNormalization", x, data(read(name + ".weight")), axis=-1, epsilon=1e-5)

    def dense(x, name):
        w = read(name + ".weight").T.copy()
        if name.startswith("model.layers"):
            scale = np.maximum(abs(w).max(axis=0), 1e-8) / 127
            w = np.rint(w / scale).astype(np.int8)
            a, s, z = op("DynamicQuantizeLinear", x, n=3)
            raw = op("MatMulInteger", a, data(w), z)
            return op("Mul", op("Cast", raw, to=T.FLOAT), op("Mul", s, data(scale)))
        return op("MatMul", x, data(w))

    def rotate(x):
        a, b = op("Split", x, axis=-1, n=2, num_outputs=2)
        rotated = op("Concat", op("Neg", b), a, axis=-1)
        prefix = "local_" if teacher and layer % 3 else ""
        return op("Add", op("Mul", x, prefix + "cos"), op("Mul", rotated, prefix + "sin"))

    emb = read("model.embeddings.tok_embeddings.weight")
    x = op("Cast", op("Gather", data(emb.astype("float16")), "tokens"), to=T.FLOAT)
    del emb
    x = norm(x, "model.embeddings.norm")
    # Every third layer attends globally. Other layers see 64 tokens either side.
    for layer in range(layers):
        name = f"model.layers.{layer}."
        v = norm(x, name + "attn_norm") if layer else x
        qkv = dense(v, name + "attn.Wqkv")
        q, k, v = [
            op("Transpose", op("Reshape", b, data([-1, heads, 64])), perm=[1, 0, 2])
            for b in op("Split", qkv, axis=-1, n=3, num_outputs=3)
        ]
        att = op("MatMul", rotate(q), op("Transpose", rotate(k), perm=[0, 2, 1]))
        att = op("Mul", att, data(np.float32(0.125)))
        if layer % 3:
            att = op("Add", att, "mask")
        att = op("MatMul", op("Softmax", att, axis=-1), v)
        mix = op("Reshape", op("Transpose", att, perm=[1, 0, 2]), data([-1, heads * 64]))
        x = op("Add", x, dense(mix, name + "attn.Wo"))
        v = dense(norm(x, name + "mlp_norm"), name + "mlp.Wi")
        a, b = op("Split", v, axis=-1, n=2, num_outputs=2)
        x = op("Add", x, dense(op("Mul", op("Gelu", a), b), name + "mlp.Wo"))
    x = norm(op("Gather", x, data([-2])), "model.final_norm")
    x = norm(op("Gelu", dense(x, "head.dense")), "head.norm")
    y = op("Add", dense(x, "decoder"), data(read("decoder.bias")))
    val = h.make_tensor_value_info
    inputs = [val("tokens", T.INT64, ["n"]), val("mask", T.FLOAT, ["n", "n"])] + [
        val(k, T.FLOAT, ["n", 64]) for k in ["sin", "cos"]
    ]
    g = h.make_graph(nodes, "wsd", inputs, [val(y, T.FLOAT, [1, 128])], constants)
    opsets = [h.make_opsetid("", 20)]
    if teacher:
        # ModernBERT uses a different rotary base for sliding attention.
        # Embed the local tables so both models use the same worker inputs.
        angles = np.tile(np.outer(np.arange(256), 10000.0 ** (-np.arange(0, 64, 2) / 64)), (1, 2))
        g.initializer.append(numpy_helper.from_array(np.array([0], dtype="int64"), "local_start"))
        for name, trig in (("local_sin", np.sin), ("local_cos", np.cos)):
            table = numpy_helper.from_array(trig(angles).astype("float32"), name + "_table")
            g.initializer.append(table)
            g.node.insert(0, h.make_node("Slice", [table.name, "local_start", "local_length"], [name]))
        g.node.insert(0, h.make_node("Shape", ["tokens"], ["local_length"]))
    save(h.make_model(g, opset_imports=opsets, ir_version=9), output)


if __name__ == "__main__":
    sys.path.insert(0, sys.argv[1])
    convert(teacher=sys.argv[2:] == ["--fallback"])
