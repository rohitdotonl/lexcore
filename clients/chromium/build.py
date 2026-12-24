"""Build an unpacked Linux extension or register its host for one local extension ID."""
import argparse
import json
from pathlib import Path
import re
import shutil

source = Path(__file__).resolve().parent


def build(folder):
    folder.mkdir(parents=True, exist_ok=False)
    for name in ("manifest.json", "background.js", "popup.js", "popup.html"):
        shutil.copyfile(source / name, folder / name)
    # Classic scripts injected by chrome.scripting cannot use ES module syntax.
    client = (source.parent / "lexcore.mjs").read_text()
    script = re.sub(r"^export function ", "function ", client, flags=re.M)
    (folder / "selection.js").write_text("(() => {\n" + script + "\nreturn documentSelection()\n})()\n")


def register(browser, extension):
    if not re.fullmatch("[a-p]{32}", extension):
        raise ValueError("Expected the 32-letter ID from the extensions page")
    host = Path.home() / ".local/lib/lexcore-selection/host.py"
    host.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source / "host.py", host)
    host.chmod(0o700)
    directory = Path.home() / ".config" / browser / "NativeMessagingHosts"
    directory.mkdir(parents=True, exist_ok=True)
    manifest = {"name": "org.lexcore.selection", "type": "stdio", "path": str(host),
                "description": "Local LexCore dictionary",
                "allowed_origins": [f"chrome-extension://{extension}/"]}
    (directory / "org.lexcore.selection.json").write_text(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--build", type=Path, metavar="NEW_DIRECTORY")
    mode.add_argument("--register", metavar="EXTENSION_ID")
    parser.add_argument("--browser", choices=("chromium", "google-chrome"), default="chromium")
    args = parser.parse_args()
    if args.build:
        build(args.build)
    else:
        register(args.browser, args.register)
