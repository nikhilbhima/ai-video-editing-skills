#!/usr/bin/env python3
"""Word timings for a voice take, so words land on screen as they are said
(and the film still reads with the sound off, which is how X plays it).

Engines:
  whisper     free, local (whisper.cpp's `whisper-cli`). Needs a ggml model
              file: --model PATH or $WHISPER_MODEL. Default engine.
  elevenlabs  paid. With --text (the script you already have) it uses Forced
              Alignment, the most exact option; without it, Scribe v2.
              Key: ELEVENLABS_API_KEY.
  mistral     paid. Mistral's Transcribe 3 models give segment times only, so
              this uses the older voxtral-mini-2602, which still gives word
              times but is deprecated (retires 2027-04-30). Key: MISTRAL_API_KEY.

Usage:
  python3 words.py audio/voice/hook_a.wav
  python3 words.py audio/voice/hook_a.wav --engine elevenlabs --text "Lost a note again?"
  python3 words.py take.wav --model ~/.cache/whisper/ggml-base.en.bin --lang en
  python3 words.py take.wav --raw          # whisper's own times, no correction

The whisper engine corrects whisper's word starts (which drift ~100 ms): it asks
for DTW token times and puts each word on the strongest rise in loudness between
the previous word and its own token. Keep the model's file name (ggml-base.en.bin
etc.), which names the DTW preset.

Writes <audio>.words.json:
  {"text": "...", "engine": "...", "words": [{"w": "Still", "a": 0.12, "b": 0.41}, ...]}
(a = start, b = end, seconds from the start of the file). voicedata.py reads it.
Needs: python3, ffmpeg (+ whisper-cli for the free engine).
"""
import argparse
import glob
import json
import os
import shutil
import ssl
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import uuid

UA = "ai-video-editing-skills/1.0"
MODEL_HINT = ("No whisper model found. Ask the user first, then download one (base.en is ~150 MB, small ~490 MB):\n"
              "  mkdir -p ~/.cache/whisper && curl -L -o ~/.cache/whisper/ggml-base.en.bin "
              "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.en.bin\n"
              "Then pass --model ~/.cache/whisper/ggml-base.en.bin or export WHISPER_MODEL=...")



def audio_seconds(path):
    """Length of an audio file in seconds via ffprobe, or None."""
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "json", path], capture_output=True, text=True)
        return round(float(json.loads(r.stdout)["format"]["duration"]), 3)
    except (OSError, ValueError, KeyError, TypeError):
        return None

def urlopen(req, timeout=300):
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
        sys.exit("HTTPS certificate check failed; `pip install certifi` or run Python's 'Install Certificates.command'.")
    return urllib.request.urlopen(req, timeout=timeout, context=ctx)


def key(name):
    v = os.environ.get(name, "").strip()
    if not v:
        sys.exit(f"{name} is not set (export {name}=...). It is never printed.")
    return v


def multipart(fields, file_field, path):
    b = uuid.uuid4().hex
    parts = []
    for k, v in fields:
        parts.append(f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode())
    parts.append((f"--{b}\r\nContent-Disposition: form-data; name=\"{file_field}\"; filename=\"{os.path.basename(path)}\"\r\n"
                  "Content-Type: application/octet-stream\r\n\r\n").encode() + open(path, "rb").read() + b"\r\n")
    parts.append(f"--{b}--\r\n".encode())
    return b"".join(parts), "multipart/form-data; boundary=" + b


def post(url, headers, fields, path):
    body, ctype = multipart(fields, "file", path)
    req = urllib.request.Request(url, data=body, method="POST",
                                 headers={**headers, "Content-Type": ctype, "User-Agent": UA})
    try:
        with urlopen(req) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read()[:300].decode(errors='replace')}")


def clean(words):
    out = []
    for w in words:
        t = w["w"].strip()
        if not t:
            continue
        if out and all(not c.isalnum() for c in t):  # bare punctuation joins the word before
            out[-1]["w"] += t
            out[-1]["b"] = max(out[-1]["b"], w["b"])
            continue
        out.append({"w": t, "a": round(float(w["a"]), 3), "b": round(float(w["b"]), 3)})
    return out


def find_model(arg):
    for p in [arg, os.environ.get("WHISPER_MODEL")]:
        if p:
            p = os.path.expanduser(p)
            if os.path.exists(p):
                return p
            sys.exit(f"whisper model not found: {p}")
    pats = ["~/.cache/whisper/ggml-*.bin", "~/.cache/whisper.cpp/ggml-*.bin", "./models/ggml-*.bin",
            "/opt/homebrew/share/whisper-cpp/*.bin", "/usr/local/share/whisper-cpp/*.bin", "/usr/share/whisper-cpp/*.bin"]
    for pat in pats:
        hits = sorted(glob.glob(os.path.expanduser(pat)))
        if hits:
            return hits[0]
    sys.exit(MODEL_HINT)


DTW_PRESETS = ["tiny.en", "tiny", "base.en", "base", "small.en", "small", "medium.en", "medium",
               "large.v1", "large.v2", "large.v3.turbo", "large.v3"]


def dtw_preset(model):
    """whisper.cpp's DTW needs the model's preset name: ggml-base.en.bin -> base.en"""
    name = os.path.basename(model).lower()
    name = name.removeprefix("ggml-").removesuffix(".bin")
    name = name.split("-q")[0].replace("-", ".")  # drop a quantization suffix; large-v3 -> large.v3
    return name if name in DTW_PRESETS else None


def energy_db(wav16):
    """10 ms RMS in dB every 5 ms of a 16 kHz mono WAV"""
    import wave as _wave
    import numpy as np
    w = _wave.open(wav16)
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    hop, win = 80, 160
    if len(x) < win:
        return np.zeros(1)
    fr = np.lib.stride_tricks.sliding_window_view(x, win)[::hop]
    return 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)


def place_starts(db, words):
    """Where each word really starts. Whisper's own word times drift by 100 ms or
    more. DTW gives each token a time inside it; a word must start between the
    previous word's DTW time and its own, so take the strongest energy rise in that
    span (10 ms level against the 40 ms before it). Measured on Kokoro takes with
    known word starts: mean error 118 -> 13 ms with pauses between words, 144 -> 54 ms
    in continuous speech."""
    starts, prev_d, prev_a = [], 0.0, -1.0
    for w in words:
        lo = max(prev_d, prev_a + 0.08, 0.0)
        hi = max(lo + 0.02, w["dtw"] - 0.02)
        i0, i1 = max(8, int(lo * 200)), min(len(db), int(hi * 200))
        rises = [(db[i] - db[i - 8:i].mean(), i) for i in range(i0, i1)]
        if rises and max(rises)[0] > 3:
            a = max(rises)[1] / 200
        else:
            a = min(max(w["a"], lo), hi)
        starts.append(a)
        prev_d, prev_a = w["dtw"], a
    return starts


def run_whisper(path, model, lang, raw=False):
    exe = shutil.which("whisper-cli") or shutil.which("whisper-cpp") or shutil.which("main")
    if not exe:
        sys.exit("whisper-cli is not installed. Ask the user first, then: macOS `brew install whisper-cpp`; "
                 "Windows/Linux: build from https://github.com/ggml-org/whisper.cpp")
    model = find_model(model)
    preset = None if raw else dtw_preset(model)
    with tempfile.TemporaryDirectory() as d:
        wav = os.path.join(d, "in.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", wav],
                       check=True)
        base = os.path.join(d, "out")
        cmd = [exe, "-m", model, "-f", wav, "-ml", "1", "-sow", "-ojf", "-of", base, "-np", "-l", lang]
        if preset:
            cmd += ["-dtw", preset, "-nfa"]  # DTW token times need flash attention off
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0 or not os.path.exists(base + ".json"):
            sys.exit("whisper-cli failed:\n" + (r.stderr or r.stdout)[-600:])
        d_json = json.load(open(base + ".json", encoding="utf-8", errors="replace"))
        db = energy_db(wav) if preset else None
    words = []
    for s in d_json.get("transcription", []):
        toks = [t for t in s.get("tokens", []) if not t.get("text", "").startswith("[") and any(c.isalnum() for c in t.get("text", ""))]
        dtw = toks[0].get("t_dtw", -1) / 100 if toks else -1
        words.append({"w": s["text"], "a": s["offsets"]["from"] / 1000, "b": s["offsets"]["to"] / 1000, "dtw": dtw})
    real = [w for w in words if any(c.isalnum() for c in w["w"])]
    if preset and real and all(w["dtw"] >= 0 for w in real):
        for w, a in zip(real, place_starts(db, real)):
            w["a"] = a
        for w, nxt in zip(real, real[1:] + [None]):
            w["b"] = max(w["a"] + 0.05, min(w["b"], nxt["a"]) if nxt else w["b"])
    elif not raw:
        print("  note: no DTW for this model (use a ggml-<size>[.en].bin name); word times are whisper's own and can drift ~100 ms")
    for w in words:
        w.pop("dtw", None)
    return clean(words)


def run_elevenlabs(path, text):
    h = {"xi-api-key": key("ELEVENLABS_API_KEY")}
    if text:
        d = post("https://api.elevenlabs.io/v1/forced-alignment", h, [("text", text)], path)
        return clean([{"w": w["text"], "a": w["start"], "b": w["end"]} for w in d.get("words", [])])
    d = post("https://api.elevenlabs.io/v1/speech-to-text", h,
             [("model_id", "scribe_v2"), ("timestamps_granularity", "word")], path)
    return clean([{"w": w["text"], "a": w["start"], "b": w["end"]} for w in d.get("words", []) if w.get("type") == "word"])


def run_mistral(path, model):
    h = {"Authorization": "Bearer " + key("MISTRAL_API_KEY")}
    d = post("https://api.mistral.ai/v1/audio/transcriptions", h,
             [("model", model), ("timestamp_granularities", "word")], path)
    return clean([{"w": s["text"], "a": s["start"], "b": s["end"]} for s in d.get("segments") or []])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio", nargs="+")
    ap.add_argument("--engine", choices=["whisper", "elevenlabs", "mistral"], default="whisper")
    ap.add_argument("--text", help="the known script of the take (elevenlabs forced alignment)")
    ap.add_argument("--model", help="whisper: ggml model path; mistral: model id (default voxtral-mini-2602)")
    ap.add_argument("--lang", default="auto", help="whisper language, e.g. en, fr, or auto (default)")
    ap.add_argument("--out", help="output path (only with one audio file)")
    ap.add_argument("--raw", action="store_true", help="whisper: keep whisper's own word times (no DTW, no snapping)")
    a = ap.parse_args()
    if a.out and len(a.audio) > 1:
        ap.error("--out works with one audio file only")
    for path in a.audio:
        if a.engine == "whisper":
            lang = a.lang
            if lang == "auto" and os.path.basename(find_model(a.model)).endswith(".en.bin"):
                lang = "en"
            words = run_whisper(path, a.model, lang, a.raw)
        elif a.engine == "elevenlabs":
            words = run_elevenlabs(path, a.text)
        else:
            words = run_mistral(path, a.model or "voxtral-mini-2602")
        dur = audio_seconds(path)
        if dur:  # recognisers can put the last word's end past the end of the file
            for w in words:
                w["a"], w["b"] = min(w["a"], dur), min(w["b"], dur)
        text = " ".join(w["w"] for w in words)
        out = a.out or os.path.splitext(path)[0] + ".words.json"
        json.dump({"text": text, "engine": a.engine, "words": words}, open(out, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        first = f"{words[0]['a']:.2f}s" if words else "-"
        print(f"{os.path.basename(path)}: {len(words)} words, first at {first} | {text[:90]}")
        print(f"  -> {out}")


if __name__ == "__main__":
    main()
