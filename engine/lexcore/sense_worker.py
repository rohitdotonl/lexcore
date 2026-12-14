"""Offline inference for a single marked sentence and its candidate definitions."""

import json
import os
import sys
from pathlib import Path


class Predictor:
    def __init__(self, directory):
        import numpy as np
        import onnxruntime as ort
        from tokenizers import Tokenizer

        self.np = np
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = min(os.cpu_count() or 1, 3)
        opts.inter_op_num_threads = 1
        opts.add_session_config_entry("session.intra_op.allow_spinning", "0")
        self.session = ort.InferenceSession(
            str(directory / "sense.onnx"), sess_options=opts, providers=["CPUExecutionProvider"]
        )
        self.tokenizer = Tokenizer.from_file(str(directory / "tokenizer.json"))
        self.letters = json.loads((directory / "answer_letters.json").read_text())["letters"]
        positions = np.arange(256)
        angles = np.outer(positions, 160000.0 ** (-np.arange(0, 64, 2) / 64))
        angles = np.tile(angles, (1, 2))
        self.sin = np.sin(angles).astype("f")
        self.cos = np.cos(angles).astype("f")
        self.mask = np.where(abs(positions[:, None] - positions) > 64, -1e4, 0.0).astype("f")

    def __call__(self, line, definitions):
        choices = [f"{self.letters[i]}. {text}" for i, text in enumerate(definitions)]
        while len(choices) >= 2:
            prompt = "\n".join(
                [line, *choices, self.letters[-1] + ". none of the above", "[unused0] [MASK]"]
            )
            ids = self.tokenizer.encode(prompt).ids
            n = len(ids)
            if n <= 256:
                feed = {
                    "tokens": self.np.array(ids, dtype=self.np.int64),
                    "mask": self.mask[:n, :n],
                    "sin": self.sin[:n],
                    "cos": self.cos[:n],
                }
                scores = self.session.run(None, feed)[0][0]
                return scores[: len(choices)].tolist() + [float(scores[-1])]
            choices.pop()
        return None


def serve():
    # The native wheels are installed separately from the read-only data. Do
    # not add the dictionary or the working directory to Python's import path.
    sys.path.insert(0, sys.argv[1])
    model = Predictor(Path(sys.argv[2]))
    print("ready", flush=True)
    for request in sys.stdin.buffer:
        line, definitions = json.loads(request)
        print(json.dumps(model(line, definitions), allow_nan=False), flush=True)


if __name__ == "__main__":
    serve()
