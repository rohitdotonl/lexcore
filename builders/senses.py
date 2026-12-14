"""Install the optional offline English sense ranker in a private directory."""

import os
import shutil
import subprocess
import sys
from hashlib import file_digest
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

from lexcore import contextual

REVISION = "8751b577199d1bb95b74fa2457da7065d57100ae"
URL = f"https://huggingface.co/sign/Ettin-150m-WSD/resolve/{REVISION}/"
WEIGHTS = "f588076604118fed90afb7c9763a877c4cdf9eb05f3bd2faa7574e9b18099535"
PACKAGES = (
    "onnx==1.23.2",
    "onnxruntime==1.32.0",
    "tokenizers==0.23.3",
    "numpy==2.5.5; python_version >= '3.12'",
    "numpy==2.4.4; python_version < '3.12'",
)


def prepare(stage, inputs):
    for name, expected in (
        ("model.safetensors", WEIGHTS),
        ("tokenizer.json", contextual.FILES["tokenizer.json"]),
        ("answer_letters.json", contextual.FILES["answer_letters.json"]),
    ):
        source = (inputs / "ettin" / name).open("rb") if inputs else urlopen(URL + name, timeout=120)
        with source as src, (stage / name).open("wb") as out:
            while block := src.read(1 << 20):
                if out.tell() + len(block) > 300_000_000:
                    raise ValueError("Unexpected checkpoint size")
                out.write(block)
        with (stage / name).open("rb") as stream:
            if file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError(f"Unexpected model file: {name}")


def check(stage, runtime):
    if not contextual.verified(stage):
        raise ValueError("The local graph does not match the verified conversion")
    model = contextual.LocalModel(stage, runtime)
    try:
        options = ["a financial institution", "sloping land beside a river"]
        values = model("She deposited money at the *bank*.", options)
        if not values or values[0] <= max(values[1:]):
            raise ValueError("The local sense model failed its smoke check")
    finally:
        model.close()


def size(folder):
    return sum(p.stat().st_size for p in folder.rglob("*") if p.is_file())


def build(directory, inputs=None):
    from install import publish

    runtime = contextual.runtime_path()
    target = directory / "senses"
    if runtime.is_dir() and all((target / f).is_file() for f in contextual.FILES):
        try:
            check(target, runtime)
            return
        except (OSError, ValueError):
            pass
    if not shutil.which("uv"):
        raise ValueError("Install uv to build the optional sense model")
    runtime.parent.mkdir(parents=True, exist_ok=True)
    target.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=directory) as scratch, TemporaryDirectory(dir=runtime.parent) as work:
        stage = Path(scratch)
        packages = Path(work) / "packages"
        prepare(stage, inputs)
        subprocess.run(
            [
                "uv",
                "pip",
                "install",
                "--python",
                sys.executable,
                "--only-binary=:all:",
                "--target",
                str(packages),
                *PACKAGES,
            ],
            check=True,
        )
        graph = Path(__file__).resolve().with_name("sense_graph.py")
        subprocess.run(
            [sys.executable, "-I", "-S", "-B", str(graph), str(packages)], cwd=stage, check=True
        )
        check(stage, packages)
        installed = sum(
            size(p) if p.is_dir() else p.stat().st_size
            for p in directory.iterdir()
            if p not in (stage, target)
        )
        installed += size(packages) + sum((stage / f).stat().st_size for f in contextual.FILES)
        if installed > 1_900_000_000:
            raise ValueError("The sense model would exceed the installation budget")
        backup = Path(work) / "previous"
        if runtime.exists():
            os.replace(runtime, backup)
        try:
            os.replace(packages, runtime)
            publish(stage, target, contextual.FILES)
        except BaseException:
            if runtime.exists():
                os.replace(runtime, packages)
            if backup.exists():
                os.replace(backup, runtime)
            raise
