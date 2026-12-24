"""Build the optional local semantic index from two pinned, data-only files."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

from lexcore import LexCore, discovery
from lexcore.semantic import Vectors

REVISION = "bf8b056651a2c21b8d2565580b8569da283cab23"
BASE = f"https://huggingface.co/minishlab/potion-base-8M/resolve/{REVISION}/"
FILES = {
    "model.safetensors": "f65d0f325faadc1e121c319e2faa41170d3fa07d8c89abd48ca5358d9a223de2",
    "vocab.txt": "1394523a67ddd404a825428018c0582a6998bcfa044ecbcbf1f4d71adb94c61c",
}


def build(directory, inputs=None):
    from install import publish
    directory = Path(directory)
    target = directory / "semantic"
    target.mkdir(exist_ok=True)
    index_stamps = discovery.index_signatures(directory / "discovery.sqlite3")
    receipt = target / "signature"
    if inputs is None and all((target / name).is_file() for name in FILES):
        inputs = target
        if (receipt.is_file() and receipt.read_text() in index_stamps
                and (target / "glosses.bin").is_file()
                and all(sha256((target / name).read_bytes()).hexdigest() == digest
                        for name, digest in FILES.items())):
            return
    with TemporaryDirectory(dir=target) as folder, LexCore(directory) as engine:
        stage = Path(folder)
        for name, digest in FILES.items():
            with ((Path(inputs) / name).open("rb") if inputs else urlopen(BASE + name, timeout=90)) as data:
                payload = data.read(31_000_000)
            if sha256(payload).hexdigest() != digest:
                raise ValueError(f"Unexpected semantic data for {name}")
            (stage / name).write_bytes(payload)
        index = engine._discovery()
        if index is None:
            raise ValueError("Build the local discovery index first")
        model = Vectors(stage)
        try:
            with (stage / "glosses.bin").open("wb") as output:
                for i, (rowid, text) in enumerate(index.execute(
                        "select rowid,gloss from meanings order by rowid"), 1):
                    if i != rowid:
                        raise ValueError("Non-contiguous meaning index")
                    output.write(model.code(model.embed(text)).to_bytes(32, "little"))
        finally:
            model.close()
        size = sum(p.stat().st_size for p in directory.glob("*.sqlite3"))
        size += sum(p.stat().st_size for p in stage.iterdir())
        if size > 1_900_000_000:
            raise ValueError("Semantic index exceeds installation budget")
        if discovery.index_signatures(directory / "discovery.sqlite3") != index_stamps:
            raise ValueError("Discovery index changed during semantic build")
        (stage / "signature").write_text(index_stamps[0])
        publish(stage, target, (*FILES, "glosses.bin", "signature"))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--inputs", type=Path)
    args = parser.parse_args()
    build(args.directory, args.inputs)
