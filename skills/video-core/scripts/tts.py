#!/usr/bin/env python3
"""Voiceover takes from a lines file, with one of four providers.

  elevenlabs  paid, best quality. Key: ELEVENLABS_API_KEY. Free plans are
              non-commercial and need attribution: use a paid plan for a
              published film. Voice = an ElevenLabs voice_id.
  mistral     paid, cheap, 35+ languages, phoneme hints for brand names.
              Key: MISTRAL_API_KEY. Voice = a PRESET slug such as
              gb_jane_neutral or voice_1788 (list them with `voices`).
  breeze      free, local, Apple silicon only: Breeze TTS 2 on MLX, the best
              free voice. Voice = the voice described in words, e.g. "A warm
              female narrator in her thirties, calm and clear". English (and
              Chinese) only. Needs `uv tool install --python 3.12 mlx-audio`;
              the model (about 4.6 GB) downloads on the first run. Research and
              non-commercial licence: see references/licenses.md.
  kokoro      free, local, any machine, Apache-2.0 model (kokoro-onnx). Needs
              `pip install kokoro-onnx` and two model files (~330 MB) in
              --model-dir or $KOKORO_DIR. Voice = af_heart, am_michael, bf_emma ...

Lines file (UTF-8), one take per line, `#` starts a comment:
  name|voice|text
  hook_a|gb_jane_neutral|Lost a note again?
  hook_b|voice_1788|[pace=slow] Every idea starts as a scribble.
Make several takes of each line (different voices, paces), measure them with
takes.py, and let a human pick by ear. Takes that already exist are skipped,
so re-running never pays twice.

Usage:
  python3 tts.py mistral voices [--lang en]
  python3 tts.py elevenlabs voices [--all]
  python3 tts.py kokoro voices --model-dir ~/.cache/kokoro
  python3 tts.py mistral lines.txt audio/voice [--hints hints.json]
  python3 tts.py elevenlabs lines.txt audio/voice [--model eleven_v4]
  python3 tts.py breeze lines.txt audio/voice
  python3 tts.py kokoro lines.txt audio/voice --model-dir ~/.cache/kokoro

hints.json (mistral only) maps a word to its phonemes, e.g.
  {"Nginx": ["ɛ", "n", "dʒ", "ɪ", "n", "ɛ", "k", "s"]}
For ElevenLabs, spell a hard name the way it sounds in the text instead.

Every take is written as <name>.wav, 48 kHz mono 16-bit.
Keys are read from the environment and never printed.
Needs: python3, ffmpeg (mlx-audio for breeze, kokoro-onnx + numpy for kokoro).
"""
import argparse
import base64
import json
import os
import ssl
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import wave

UA = "ai-video-editing-skills/1.0"


# ---------- HTTPS with a fallback CA bundle (python.org builds ship without one)

def urlopen(req, timeout=180):
    try:
        return urllib.request.urlopen(req, timeout=timeout)
    except urllib.error.HTTPError:
        raise
    except urllib.error.URLError as e:
        if "CERTIFICATE_VERIFY_FAILED" not in str(e.reason):
            raise
    ctx = None
    try:
        import certifi  # type: ignore
        ctx = ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        if os.path.exists("/etc/ssl/cert.pem"):
            ctx = ssl.create_default_context(cafile="/etc/ssl/cert.pem")
    if ctx is None:
        sys.exit("HTTPS certificate check failed. On a python.org install run 'Install Certificates.command' "
                 "in the Python folder, or `pip install certifi`.")
    return urllib.request.urlopen(req, timeout=timeout, context=ctx)


def key(name):
    v = os.environ.get(name, "").strip()
    if not v:
        sys.exit(f"{name} is not set. Set it in your shell (export {name}=...) and run again. It is never printed.")
    return v


def request(method, url, headers, body=None, retries=3):
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers = {**headers, "Content-Type": "application/json"}
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, data=data, method=method, headers={**headers, "User-Agent": UA})
        try:
            with urlopen(req) as r:
                return r.read(), r.headers.get("Content-Type", "")
        except urllib.error.HTTPError as e:
            # 429 = rate limited, nothing was generated, safe to wait and retry
            if e.code == 429 and attempt < retries:
                wait = 5 * (attempt + 1)
                print(f"  rate limited, waiting {wait}s")
                time.sleep(wait)
                continue
            raise


def to_wav48(src_bytes, suffix, out):
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as f:
        f.write(src_bytes)
        tmp = f.name
    try:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", out],
                       check=True)
    except FileNotFoundError:
        sys.exit("ffmpeg is not on PATH. Run scripts/doctor.mjs.")
    finally:
        os.unlink(tmp)


# ---------- ElevenLabs

EL = "https://api.elevenlabs.io"


def el_voices(show_all):
    k = key("ELEVENLABS_API_KEY")
    token, n = None, 0
    while True:
        q = {"page_size": 100}
        if not show_all:
            q["voice_type"] = "default"
        if token:
            q["next_page_token"] = token
        raw, _ = request("GET", f"{EL}/v2/voices?{urllib.parse.urlencode(q)}", {"xi-api-key": k})
        d = json.loads(raw)
        for v in d.get("voices", []):
            labels = v.get("labels") or {}
            desc = ", ".join(str(x) for x in (labels.get("gender"), labels.get("accent"), labels.get("age"),
                                              labels.get("descriptive") or labels.get("description")) if x)
            print(f"{v.get('voice_id'):24s} {v.get('name', '')[:28]:28s} {v.get('category', ''):12s} {desc}")
            n += 1
        token = d.get("next_page_token")
        if not d.get("has_more") or not token:
            break
    print(f"{n} voices")


def el_speak(text, voice, out, model):
    k = key("ELEVENLABS_API_KEY")
    # mp3_44100_128 works on every plan; PCM/WAV at 44.1 kHz and up need a higher tier.
    url = f"{EL}/v1/text-to-speech/{urllib.parse.quote(voice)}?output_format=mp3_44100_128"
    raw, _ = request("POST", url, {"xi-api-key": k}, {"text": text, "model_id": model})
    to_wav48(raw, ".mp3", out)


# ---------- Mistral

MI = "https://api.mistral.ai"


def mi_voices(lang):
    k = key("MISTRAL_API_KEY")
    h = {"Authorization": "Bearer " + k}
    voices = []
    token = None
    try:
        while True:
            q = {"page_size": 100, "type": "preset"}
            if token:
                q["page_token"] = token
            raw, _ = request("GET", f"{MI}/v2/audio/voices?{urllib.parse.urlencode(q)}", h)
            d = json.loads(raw)
            page = d.get("result", d)
            voices += page.get("data") or page.get("items") or []
            token = page.get("next_page_token")
            if not token:
                break
    except urllib.error.HTTPError:
        # older offset-paginated endpoint; it 422s without a limit
        voices, off = [], 0
        while True:
            raw, _ = request("GET", f"{MI}/v1/audio/voices?limit=100&offset={off}&type=preset", h)
            d = json.loads(raw)
            items = d.get("items") or d.get("data") or (d if isinstance(d, list) else [])
            voices += items
            if len(items) < 100:
                break
            off += 100
    n = 0
    for v in voices:
        # Only preset voices. A workspace can hold other people's private voice
        # clones (type "custom"): never list or use them.
        if v.get("type") != "preset":
            continue
        langs = v.get("languages") or []
        if lang and not any(str(x).startswith(lang) for x in langs):
            continue
        print(f"{(v.get('slug') or v.get('id')):26s} {v.get('name', '')[:24]:24s} {str(v.get('gender') or ''):7s} {','.join(langs)}")
        n += 1
    print(f"{n} preset voices")


def mi_speak(text, voice, out, model, hints):
    k = key("MISTRAL_API_KEY")
    body = {"model": model, "input": text, "voice_id": voice, "response_format": "wav"}
    use = {w: p for w, p in (hints or {}).items() if w in text}
    if use:
        body["phoneme_hints"] = use
    raw, _ = request("POST", f"{MI}/v1/audio/speech", {"Authorization": "Bearer " + k}, body)
    res = json.loads(raw)
    to_wav48(base64.b64decode(res["audio_data"]), ".wav", out)


# ---------- Breeze TTS 2 (local, free, Apple silicon)

BREEZE_MODEL = "mlx-community/Breeze-TTS-2-mlx-8bit"
BREEZE_CFG = 4  # how closely the voice follows its description

# Runs inside mlx-audio's own Python, so the 4.6 GB model loads once for every take.
BREEZE_WORKER = r"""
import json, sys
from mlx_audio.tts.generate import generate_audio
from mlx_audio.tts.utils import load_model
job = json.load(sys.stdin)
model = load_model(model_path=job["model"])
for t in job["takes"]:
    try:
        generate_audio(text=t["text"], model=model, instruct=t["voice"], cfg_scale=job["cfg"],
                       output_path=job["dir"], file_prefix=t["name"], audio_format="wav",
                       join_audio=True, verbose=False)
    except Exception as e:
        print(f"FAILED {t['name']}: {e}", file=sys.stderr, flush=True)
"""


def breeze_python():
    p = os.environ.get("MLX_AUDIO_PYTHON")
    if p:
        return p
    import platform
    import shutil
    if sys.platform != "darwin" or platform.machine() != "arm64":
        sys.exit("Breeze runs on Apple silicon Macs only. Use mistral or elevenlabs on this machine.")
    exe = shutil.which("mlx_audio.tts.generate") or os.path.expanduser("~/.local/bin/mlx_audio.tts.generate")
    if os.path.exists(exe):
        first = open(exe, "rb").readline().decode(errors="replace")
        if first.startswith("#!") and os.path.exists(first[2:].split()[0]):
            return first[2:].split()[0]
    sys.exit("mlx-audio is not installed. Ask the user first (about 0.5 GB, plus a 4.6 GB model on the "
             "first run), then: uv tool install --python 3.12 mlx-audio")


def breeze_takes(todo):
    """todo = [(name, voice, text, out)]. Returns the names that were made."""
    py = breeze_python()
    made = []
    with tempfile.TemporaryDirectory() as d:
        job = {"model": BREEZE_MODEL, "cfg": BREEZE_CFG, "dir": d,
               "takes": [{"name": n, "voice": v, "text": t} for n, v, t, _ in todo]}
        # stdout carries only progress chatter; errors and the first-run download show on stderr
        subprocess.run([py, "-c", BREEZE_WORKER], input=json.dumps(job), text=True, stdout=subprocess.DEVNULL)
        for name, _, _, out in todo:
            src = os.path.join(d, name + ".wav")
            if os.path.exists(src):
                to_wav48(open(src, "rb").read(), ".wav", out)
                made.append(name)
    return made


# ---------- Kokoro (local, free)

KOKORO_FILES = ("kokoro-v1.0.onnx", "voices-v1.0.bin")
KOKORO_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/"
KOKORO_LANG = {"a": "en-us", "b": "en-gb", "e": "es", "f": "fr-fr", "h": "hi", "i": "it", "j": "ja", "p": "pt-br", "z": "cmn"}


def kokoro_engine(model_dir):
    d = os.path.expanduser(model_dir or os.environ.get("KOKORO_DIR") or "~/.cache/kokoro")
    paths = [os.path.join(d, f) for f in KOKORO_FILES]
    missing = [p for p in paths if not os.path.exists(p)]
    if missing:
        lines = "\n".join(f"  curl -L -o {os.path.join(d, f)} {KOKORO_URL}{f}" for f in KOKORO_FILES)
        sys.exit(f"Kokoro model files are missing in {d}. Ask the user first (about 330 MB), then:\n  mkdir -p {d}\n{lines}")
    try:
        from kokoro_onnx import Kokoro, EspeakConfig  # type: ignore
        import espeakng_loader  # type: ignore
    except ImportError:
        sys.exit("kokoro-onnx is not installed. Ask the user first, then: pip install kokoro-onnx "
                 "(inside a venv, e.g. `uv venv && uv pip install kokoro-onnx`).")
    # espeak-ng silently ignores a data folder whose path is longer than about 160 characters,
    # falls back to a path from the machine that built it, and exits. A venv deep inside a long
    # folder hits this. Keep a copy (about 19 MB) in the short temp folder when the path is long.
    data = espeakng_loader.get_data_path()
    if len(os.path.realpath(data)) > 120:
        short = os.path.join(tempfile.gettempdir(), "kokoro-espeak-ng-data")
        if not os.path.isdir(short):
            import shutil
            shutil.copytree(data, short)
        data = short
    return Kokoro(*paths, espeak_config=EspeakConfig(data_path=data))


def ko_voices(model_dir):
    eng = kokoro_engine(model_dir)
    vs = sorted(eng.get_voices())
    for v in vs:
        print(f"{v:16s} {KOKORO_LANG.get(v[0], '?')}")
    print(f"{len(vs)} voices (first letter = language, second = f/m)")


def ko_speak(eng, text, voice, out, speed):
    import numpy as np
    samples, sr = eng.create(text, voice=voice, speed=speed, lang=KOKORO_LANG.get(voice[0], "en-us"))
    x = np.asarray(samples, dtype=np.float32)
    peak = float(np.max(np.abs(x))) if x.size else 0.0
    if peak > 0.891:  # keep 1 dB of headroom; Kokoro can hit full scale
        x *= 0.891 / peak
    pcm = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        tmp = f.name
    with wave.open(tmp, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(int(sr))
        w.writeframes(pcm.tobytes())
    data = open(tmp, "rb").read()
    os.unlink(tmp)
    to_wav48(data, ".wav", out)


# ---------- main

def read_lines(path):
    rows = []
    for n, line in enumerate(open(path, encoding="utf-8"), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("|", 2)
        if len(parts) != 3:
            sys.exit(f"{path}:{n}: expected name|voice|text")
        rows.append(tuple(p.strip() for p in parts))
    return rows


def main():
    ap = argparse.ArgumentParser(description="Voiceover takes from a lines file (elevenlabs, mistral, breeze or kokoro).",
                                 epilog="Run with -h and read the top of this file for the lines format.")
    ap.add_argument("provider", choices=["elevenlabs", "mistral", "breeze", "kokoro"])
    ap.add_argument("lines", help="lines file, or the word 'voices' to list voices")
    ap.add_argument("outdir", nargs="?")
    ap.add_argument("--model", help="model id (default: elevenlabs eleven_v4, mistral voxtral-mini-tts-3-0)")
    ap.add_argument("--hints", help="JSON of phoneme hints (mistral)")
    ap.add_argument("--model-dir", help="kokoro model folder (default $KOKORO_DIR or ~/.cache/kokoro)")
    ap.add_argument("--speed", type=float, default=1.0, help="kokoro speed (default 1.0)")
    ap.add_argument("--lang", help="filter the mistral voice list by language code, e.g. en, fr")
    ap.add_argument("--all", action="store_true", help="elevenlabs: list every voice in the account, not only the defaults")
    a = ap.parse_args()

    if a.lines == "voices":
        {"elevenlabs": lambda: el_voices(a.all), "mistral": lambda: mi_voices(a.lang),
         "breeze": lambda: print("Breeze has no voice list: describe the voice in words in the voice column."),
         "kokoro": lambda: ko_voices(a.model_dir)}[a.provider]()
        return
    if not a.outdir:
        ap.error("outdir is required when generating takes")
    os.makedirs(a.outdir, exist_ok=True)
    rows = read_lines(a.lines)
    hints = json.load(open(a.hints, encoding="utf-8")) if a.hints else None
    eng = kokoro_engine(a.model_dir) if a.provider == "kokoro" else None
    made = skipped = failed = 0
    todo = []
    for name, voice, text in rows:
        out = os.path.join(a.outdir, name + ".wav")
        if os.path.exists(out) or any(n == name for n, *_ in todo):
            skipped += 1
            continue
        if a.provider == "breeze":
            todo.append((name, voice, text, out))
            continue
        try:
            if a.provider == "elevenlabs":
                el_speak(text, voice, out, a.model or "eleven_v4")
            elif a.provider == "mistral":
                mi_speak(text, voice, out, a.model or "voxtral-mini-tts-3-0", hints)
            else:
                ko_speak(eng, text, voice, out, a.speed)
            made += 1
            print("made", name)
        except urllib.error.HTTPError as e:
            failed += 1
            print(f"REFUSED {name}: HTTP {e.code} {e.read()[:240].decode(errors='replace')}")
            if e.code == 403:
                print("  a 403 is often a content guardrail: shorten the line or split it into clauses")
    if todo:
        done = breeze_takes(todo)
        for name, *_ in todo:
            if name in done:
                made += 1
                print("made", name)
            else:
                failed += 1
                print("FAILED", name)
    print(f"{made} made, {skipped} already there, {failed} refused or failed -> {a.outdir}")


if __name__ == "__main__":
    main()
