import fcntl
import hashlib
import os
import re
import subprocess
import tempfile
from http.client import HTTPException
from pathlib import Path
from urllib.error import URLError
from urllib.parse import quote, unquote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from . import data_path, normalized

CACHE_LIMIT = 32 * 1024**2


def recording_url(value):
    if not isinstance(value, str) or len(value) > 900:
        return ""
    try:
        url = urlsplit(value)
    except ValueError:
        return ""
    if (
        url.scheme != "https"
        or url.netloc != "upload.wikimedia.org"
        or url.query
        or url.fragment
    ):
        return ""
    match = re.fullmatch(r"/wikipedia/commons/[a-f0-9]/[a-f0-9]{2}/([^/]+)", url.path)
    if not match:
        return ""
    name = unquote(match[1])
    if (
        not name.lower().endswith((".ogg", ".oga", ".wav", ".mp3"))
        or "/" in name
        or "\\" in name
    ):
        return ""
    return f"https://upload.wikimedia.org{url.path.rsplit('/', 1)[0]}/{quote(name)}"


MAX_RECORDING_BYTES = 1_500_000


class NoRecordingRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch(url):
    url = recording_url(url)
    if not url:
        return False
    try:
        cache = (
            Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
            / "dictionary/audio"
        )
        dest = cache / (hashlib.sha256(url.encode()).hexdigest() + ".audio")
        if dest.is_file() and dest.stat().st_size <= MAX_RECORDING_BYTES:
            payload = dest.read_bytes()
            if valid(payload):
                dest.touch()
                return payload
        opener = build_opener(NoRecordingRedirect())
        request = Request(
            url,
            headers={
                "User-Agent": "Lemma (https://github.com/rohitdotonl/lemma)"
            },
        )
        with opener.open(request, timeout=3) as response:
            content_type = response.headers.get_content_type()
            if content_type not in {
                "application/ogg",
                "application/octet-stream",
            } and not content_type.startswith("audio/"):
                return False
            payload = response.read(MAX_RECORDING_BYTES + 1)
        if not valid(payload):
            return None
        try:
            cache.mkdir(parents=True, mode=0o700, exist_ok=True)
            with (cache / ".lock").open("a") as lock:
                fcntl.flock(lock, fcntl.LOCK_EX)
                total = len(payload)
                for item in sorted(
                    cache.glob("*.audio"),
                    key=lambda p: p.stat().st_mtime_ns,
                    reverse=True,
                ):
                    total += item.stat().st_size
                    if total > CACHE_LIMIT:
                        item.unlink()
                with tempfile.NamedTemporaryFile(dir=cache, delete=False) as temp:
                    temp.write(payload)
                os.replace(temp.name, dest)
        except OSError:
            pass
        return payload
    except (OSError, URLError, HTTPException):
        return None


def valid(payload):
    return len(payload) <= MAX_RECORDING_BYTES and payload.startswith(
        (b"OggS", b"RIFF", b"ID3", b"\xff")
    )


def play(payload):
    if not payload:
        return False
    try:
        return (
            subprocess.run(
                [
                    "mpv",
                    "--no-config",
                    "--no-terminal",
                    "--no-video",
                    "--cache=no",
                    "--",
                    "-",
                ],
                input=payload,
                check=False,
                timeout=15,
            ).returncode
            == 0
        )
    except (OSError, subprocess.SubprocessError):
        return False


def play_recording(url):
    return play(fetch(url))


# eSpeak otherwise pronounces both senses of "bass" like "base".
# Only these constants, never user-supplied phonemes, enter eSpeak markup.
OFFENCE = [("ˈɒ", "'0fEns"), ("ˈɑ", "'A:fEns"), ("əˈ", "@f'Ens")]
READINGS = {
    "offence": OFFENCE,
    "offense": OFFENCE,
    "read": [("ɛ", "r'Ed"), ("i", "r'i:d")],
    "lead": [("ɛ", "l'Ed"), ("i", "l'i:d")],
    "bass": [("æ", "b'as"), ("eɪ", "b'eIs")],
    "lives": [("aɪ", "l'aIvz"), ("ɪ", "l'Ivz")],
    "does": [("ʊ", "d'oUz"), ("əz", "d'Vz")],
    "genomic": [("ˈn", "dZIn'oUmIk")],
    "live": [("aɪ", "l'aIv"), ("ɪ", "l'Iv")],
    "affect": [("ˈæ", "'afEkt"), ("ə", "@f'Ekt")],
    "wind": [("ɑj", "w'aInd"), ("ɪ", "w'Ind")],
    "use": [("z", "j'u:z"), ("s", "j'u:s")],
}


# eSpeak phonemes selected only for a known contrast. Let the ordinary
# voice handle unknown IPA and words without an explicit reading.
STRESS = {
    "consult": ("k'0nsVlt", "k@ns'Vlt"),
    "excise": ("'Eks,aIz", "Eks'aIz"),
    "incense": ("'InsEns", "Ins'Ens"),
    "object": ("'0bdZEkt", "@bdZ'Ekt"),
    "permit": ("p'3:mIt", "p3m'It"),
    "present": ("pr'Ez@nt", "prIz'Ent"),
    "proceeds": ("pr'oUsi:dz", "pr@s'i:dz"),
    "protest": ("pr'oUtEst", "pr@t'Est"),
    "record": ("r'EkO@d", "rIk'o@d"),
    "refund": ("r'i:fVnd", "rIf'Vnd"),
    "subject": ("s'VbdZEkt", "s@bdZ'Ekt"),
}

ENDINGS = {
    "aggregate": "'agrIg",
    "deliberate": "dIl'Ib3r",
    "duplicate": "dj'u:plIk",
    "estimate": "'EstIm",
    "separate": "s'Ep3r",
    "underestimate": ",Vnd3r-'EstIm",
}


def voice_input(word, region, ipa):
    if word in STRESS and ipa.count("ˈ") == 1:
        initial = ipa.lstrip("/[").startswith("ˈ")
        phones = STRESS[word][0 if initial else 1]
        if region == "US":
            phones = {"p'3:mIt": "p'3:r-mIt", "r'EkO@d": "r'Ek3d",
                      "pr@t'Est": "proUt'Est", "pr'oUtEst": "pr'oUt2Est"}.get(phones, phones)
        return f"[[{phones}]]"
    if word in ENDINGS and ipa.endswith(("eɪt/", "ɛjt/", "ət/", "ɪt/")):
        stem = ENDINGS[word]
        if word == "duplicate" and region == "US":
            stem = "d'u:pl@k"
        ending = ",eIt" if ipa.endswith(("eɪt/", "ɛjt/")) else "@t"
        return f"[[{stem}{ending}]]"
    for token, phonemes in READINGS.get(word, []):
        if token in ipa:
            return f"[[{phonemes}]]"
    return word


def synthesize(word, region, ipa="", *, directory=None):
    word = normalized(word)
    if not word or region not in ("UK", "US"):
        raise ValueError("Expected a word and UK or US")
    word = voice_input(word, region, ipa)
    private = Path(directory or data_path()) / "tts/usr"
    exe = private / "bin/espeak-ng"
    env = os.environ.copy()
    cmd = ["espeak-ng"]
    if exe.is_file():
        env["LD_LIBRARY_PATH"] = str(private / "lib")
        cmd = [str(exe), "--path=" + str(private / "share")]
    cmd += ["-v", "en-gb" if region == "UK" else "en-us", "--stdout", "--stdin"]
    return subprocess.run(
        cmd, input=word.encode(), stdout=subprocess.PIPE, env=env, timeout=5, check=True
    ).stdout


def speak(word, region, ipa="", *, directory=None):
    try:
        return play(synthesize(word, region, ipa, directory=directory))
    except (OSError, subprocess.SubprocessError):
        return False
