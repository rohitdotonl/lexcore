#!/usr/bin/env bash
# Keep the call last so an interrupted download cannot start the installation.
install_lexcore() (
    set -euo pipefail
    if (( EUID == 0 )); then echo "Run as your regular user." >&2; exit 1; fi
    mode=${1:---auto}
    features=()
    case "$mode" in
        --auto|--full|--compact) ;;
        --semantic) mode=--auto; features=(--semantic) ;;
        --syntax|--senses|--fallback|--parents) features=("$mode"); mode=--full ;;
        *) echo "Use --full, --compact, --semantic, --syntax, --senses, --fallback or --parents" >&2; exit 2 ;;
    esac
    unset PYTHONPATH PYTHONHOME DICTIONARY_DATA
    /usr/bin/python3 -c 'import sys, site; sys.exit(0 if sys.version_info >= (3,11) and site.ENABLE_USER_SITE else "System Python 3.11+ with user packages is required.")'
    work=$(mktemp -d)
    trap 'rm -rf -- "$work"' EXIT
    cd "$work"
    git clone --quiet --depth 1 --branch main https://github.com/rohitdotonl/lexcore.git "$work/lexcore"
    /usr/bin/python3 "$work/lexcore/install.py" "$mode" "${features[@]}"
    /usr/bin/python3 -c 'from lexcore import LexCore
with LexCore() as engine:
    if not engine.lookup("dictionary", limit=1).get("groups"):
        raise SystemExit("LexCore lookup check failed")'
    echo "LexCore is ready. Try python3 -m lexcore lookup dictionary"
)
install_lexcore "$@"
