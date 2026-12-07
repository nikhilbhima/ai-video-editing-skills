#!/usr/bin/env python3
"""The film's whole sound from one timeline JSON, the same file the picture
reads, so picture and sound can never drift apart.

The music bed is cut from its file and faded; every voice is levelled to the
same loudness; every effect is placed by its onset or its peak (a whoosh
peaks ON the cut, an impact starts on it); the music ducks under the voices
and dips a little under the hits; the effects can share one small room; then
the mix is brought to -14 LUFS by ONE fixed gain, with a limiter that only
touches the few peaks that would go over (no pumping).

TIMELINE.json (paths are relative to the JSON file; gains in dB):
{
  "duration": 12.0,
  "T": {"hook": 0.5, "drop": 4.0, "lockup": 9.0},          # named times, seconds
  "music": {"file": "../../public/audio/score.wav", "from": 0, "at": 0,
            "fadeIn": 0.01, "fadeOutAt": 10.5, "fadeOut": 1.5, "gain": 0},
  "events": [
    {"at": "hook", "kind": "voice", "file": "../../public/audio/voice/hook.wav"},
    {"at": "drop", "kind": "sfx", "file": "../../public/audio/sfx/impact.wav", "align": "onset", "gain": -4,
     "dip": true, "layers": [{"file": "../../public/audio/rec/plate.ogg", "gain": -6, "hp": 250}]},
    {"at": "drop", "dt": -0.02, "kind": "sfx", "file": "../../public/audio/sfx/whoosh.wav", "align": "peak", "gain": -8}
  ],
  "duck": {"db": -10, "attack": 0.06, "release": 0.3},
  "room": {"t60": 0.6, "predelay": 0.015, "send": -12, "hp": 400, "lp": 8000},
  "dip": {"db": -2, "band": [800, 5000], "bandDb": -6, "attack": 0.015, "hold": 0.12, "release": 0.4},
  "voiceRms": -15,
  "loudness": {"I": -14, "TP": -1.5, "LRA": 11}
}
Event fields: at (seconds or a name in T), dt (offset added to at), kind
(voice | sfx), file, align (start | onset | peak; voice defaults to start, so
the file begins at `at` exactly as the picture assumes when it lands a word at
start + onset + word.a; sfx defaults to peak), lead (seconds; the aligned
point lands at at + dt + lead),
gain (dB), rate (playback rate, 0.9 = lower and longer), trim [a, b] (seconds
inside the file), fadeOut (seconds), pan (-1 left .. 1 right), duck (true/false;
voices duck the music by default), hp / lp (Hz: cut the lows / the highs of
this sound). "music" may also be a list of beds.

Three optional things make effects read over music, most of all on a phone:

- layers: more files for the same moment, each {file, gain, rate, hp, lp, pan,
  send, lead}. A layer's gain is added to the event's gain, and its attack
  lands on the main sound's attack (give a layer its own `align` to place it
  by the event's moment instead). Use it to put a recorded top (a knock, a
  click) over a synthesized body: a phone speaker plays almost nothing under
  300 Hz.
- "room": one small shared reverb for every effect, so they sound like they
  are in the same place. `send` (dB) is how much of each effect goes into it;
  an event or layer can set its own `send`, or false to stay dry. Sounds that
  are mostly bass stay dry on their own (bass in a reverb turns to mud). The
  room's return is cut below `hp` and above `lp`. Voices and music never go in.
- "dip": the music steps back for a moment under an event marked "dip": true:
  by `db` everywhere and by `bandDb` between the two `band` frequencies, where
  the ear picks out clicks and hits. It follows the event times, so it cannot
  pump. Mark only the few big moments.

Usage:
  python3 mix.py src/data/timeline.json public/audio/mix.wav
  python3 mix.py src/data/timeline.json public/audio/mix.wav --stems out/stems
Then check it (mixcheck.py), render the picture with --muted and put this WAV on it with
  python3 master.py out/film.mp4 out/film-master.mp4 --audio public/audio/mix.wav
(sample-exact; a mix rendered inside Remotion lands ~43 ms late).
Needs: python3, numpy, ffmpeg.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

SR = 48000
# the mix is written this far under the promised true peak, so the AAC encode in master.py has room
ENCODE_ROOM = 0.5
_cache = {}


def load(path, rate=1.0):
    k = (path, rate)
    if k in _cache:
        return _cache[k].copy()
    if not os.path.exists(path):
        sys.exit(f"missing file: {path}")
    # bring the file to 48 kHz first, so `rate` means the same thing for a 44.1 kHz source
    af = ["-af", f"aresample={SR},asetrate={int(SR * rate)},aresample={SR}"] if rate != 1.0 else []
    try:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, *af, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
    except FileNotFoundError:
        sys.exit("ffmpeg is not on PATH. Run scripts/doctor.mjs.")
    except subprocess.CalledProcessError as e:
        sys.exit(f"ffmpeg could not read {path}: {e.stderr.decode(errors='replace')[-200:]}")
    x = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()
    _cache[k] = x
    return x.copy()


def g(db):
    return 10 ** (db / 20)


def onset_of(x, below=-30):
    m = np.abs(x).sum(1)
    pk = m.max()
    return int(np.argmax(m > pk * g(below))) if pk > 0 else 0


def peak_of(x):
    m = np.abs(x).sum(1)
    k = SR // 100
    env = np.convolve(m, np.ones(k) / k, mode="same")
    return int(np.argmax(env))


def band(x, lo=None, hi=None, order=2):
    """Cut below `lo` and above `hi` (Hz) without shifting anything in time."""
    n = len(x)
    if n < 16 or not (lo or hi):
        return x
    pad = min(n, SR // 5)
    X = np.fft.rfft(np.concatenate([x, np.zeros((pad,) + x.shape[1:], x.dtype)]), axis=0)
    f = np.maximum(np.fft.rfftfreq(n + pad, 1 / SR), 1e-9)
    H = np.ones_like(f)
    if lo:
        H /= np.sqrt(1 + (lo / f) ** (2 * order))
    if hi:
        H /= np.sqrt(1 + (f / hi) ** (2 * order))
    y = np.fft.irfft(X * (H[:, None] if x.ndim == 2 else H), n + pad, axis=0)[:n]
    return y.astype(np.float32)


def low_share(x, edge=300.0):
    """How much of a sound's energy is under `edge` Hz (0..1)."""
    m = x.mean(1) if x.ndim == 2 else x
    if len(m) < 16:
        return 0.0
    P = np.abs(np.fft.rfft(m)) ** 2
    f = np.fft.rfftfreq(len(m), 1 / SR)
    return float(P[f < edge].sum() / (P.sum() + 1e-20))


def room_ir(t60=0.6, predelay=0.015, seed=1, damp=0.55):
    """A small room as an impulse response: noise that dies away, the highs sooner
    than the lows, a few early echoes, different in each ear. Its energy is 1, so
    `send` in dB is the reverb's level against the dry sound."""
    rng = np.random.default_rng(seed)
    n = int(t60 * 1.2 * SR)
    t = np.arange(n) / SR
    pre = int(predelay * SR)
    out = np.zeros((pre + n, 2), dtype=np.float64)
    for ch in range(2):
        noise = rng.standard_normal(n)
        lows = band(noise.astype(np.float32), hi=2500).astype(np.float64)
        tail = lows * 10 ** (-3 * t / t60) + (noise - lows) * 10 ** (-3 * t / (t60 * damp))
        tail *= np.minimum(1.0, t / 0.004)
        for k in range(6):
            d = int(rng.uniform(0.003, 0.03) * SR)
            tail[d] += rng.choice([-1.0, 1.0]) * rng.uniform(5, 9) * 0.82 ** k
        out[pre:, ch] = tail / np.sqrt((tail ** 2).sum())
    return out


def convolve(x, ir):
    n = len(x) + len(ir) - 1
    N = 1 << (n - 1).bit_length()
    out = np.empty((n, 2), dtype=np.float32)
    for c in range(2):
        out[:, c] = np.fft.irfft(np.fft.rfft(x[:, c], N) * np.fft.rfft(ir[:, c], N), N)[:n]
    return out


class Bus:
    def __init__(self, seconds):
        self.buf = np.zeros((int(seconds * SR) + SR, 2), dtype=np.float32)

    def put(self, x, t, gain=1.0):
        i = int(round(t * SR))
        if i < 0:
            x, i = x[-i:], 0
        n = min(len(x), len(self.buf) - i)
        if n > 0:
            self.buf[i:i + n] += x[:n] * gain
        return n < len(x)


def resolve_time(e, T):
    at = e["at"]
    if isinstance(at, str):
        if at not in T:
            sys.exit(f"event time '{at}' is not in T")
        at = T[at]
    return float(at) + float(e.get("dt", 0))


def bed(m, base, dur, T):
    x = load(os.path.join(base, m["file"]))
    at = float(T[m["at"]]) if isinstance(m.get("at"), str) else float(m.get("at", 0))
    a = int(float(m.get("from", 0)) * SR)
    seg = x[a:a + int((dur - at + 1) * SR)].copy()
    fi = max(1, int(float(m.get("fadeIn", 0.01)) * SR))
    seg[:fi] *= np.linspace(0, 1, min(fi, len(seg)))[:, None]
    if "fadeOutAt" in m:
        fo_at = int((float(m["fadeOutAt"]) - at) * SR)
        fo = int(float(m.get("fadeOut", 1.0)) * SR)
        if 0 <= fo_at < len(seg):
            ramp = np.ones(len(seg), dtype=np.float32)
            k = min(fo, len(seg) - fo_at)
            ramp[fo_at:fo_at + k] = np.cos(np.linspace(0, np.pi / 2, k)) ** 2
            ramp[fo_at + k:] = 0
            seg *= ramp[:, None]
    return seg, at, g(float(m.get("gain", 0)))


def shape(e, part, kind, base):
    """One file of an event, loaded, trimmed, filtered and panned."""
    path = part.get("file") or part.get(kind)
    if not path:
        sys.exit(f"event without a file: {e}")
    x = load(os.path.join(base, path), float(part.get("rate", e.get("rate", 1.0))))
    if "trim" in part:
        t0, t1 = part["trim"]
        x = x[int(float(t0) * SR):int(float(t1) * SR)]
    if part.get("fadeOut"):
        f = min(len(x), int(float(part["fadeOut"]) * SR))
        x[-f:] *= np.linspace(1, 0, f)[:, None]
    if part.get("hp") or part.get("lp"):
        x = band(x, part.get("hp"), part.get("lp"))
    pan = part.get("pan", e.get("pan"))
    if pan is not None:
        p = (float(pan) + 1) * np.pi / 4
        x = np.stack([x.mean(1) * np.cos(p), x.mean(1) * np.sin(p)], 1) * np.sqrt(2)
    return x, path


def build(spec, base):
    """Everything up to the sum: the music, the voices and the effects as three
    stems, plus where every event landed."""
    T = spec.get("T", {})
    dur = float(spec["duration"])
    music, voices, fx, sends = Bus(dur), Bus(dur), Bus(dur), Bus(dur)
    vrms = float(spec.get("voiceRms", -15))
    room = spec.get("room") or None
    room_send = float(room.get("send", -12)) if room else None

    beds = spec.get("music") or []
    for m in beds if isinstance(beds, list) else [beds]:
        seg, at, gain = bed(m, base, dur, T)
        music.put(seg, at, gain)

    duck_spans, dips, late, placed = [], [], [], []
    for n_ev, e in enumerate(spec.get("events", [])):
        kind = e.get("kind") or ("voice" if "voice" in e else "sfx")
        t = resolve_time(e, T)
        moment = t + float(e.get("lead", 0))
        own = np.zeros((0, 2), dtype=np.float32)
        own_start = None
        files = []
        for li, part in enumerate([e] + list(e.get("layers", []))):
            x, path = shape(e, part, kind, base)
            files.append(os.path.basename(path))
            if li and "align" not in part:
                # a layer's attack lands on the main sound's attack, wherever that was placed
                start = main_onset - onset_of(x) / SR + float(part.get("lead", 0))
            else:
                align = part.get("align", "start" if kind == "voice" else "peak")
                idx = {"start": 0, "onset": onset_of(x), "peak": peak_of(x)}.get(align)
                if idx is None:
                    sys.exit(f"unknown align '{align}' in {e}")
                start = moment + float(part.get("lead", 0) if li else 0) - idx / SR
            if not li:
                main_onset = start + onset_of(x) / SR
            gain = g(float(e.get("gain", 0)) + (float(part.get("gain", 0)) if li else 0))
            if kind == "voice":
                loud = x[np.abs(x).sum(1) > 1e-3]
                rms = np.sqrt(np.mean(loud ** 2)) + 1e-9 if len(loud) else 1.0
                x *= g(vrms) / rms
                cut = voices.put(x, start, gain)
                if e.get("duck", True):
                    duck_spans.append((start, start + len(x) / SR))
            else:
                cut = fx.put(x, start, gain)
                if e.get("duck"):
                    duck_spans.append((start, start + len(x) / SR))
                if room:
                    s = part.get("send", e.get("send", "auto"))
                    if s == "auto":
                        s = None if low_share(x) > 0.7 else room_send
                    if s is not None and s is not False:
                        sends.put(x, start, gain * g(float(s)))
            if cut:
                late.append(os.path.basename(path))
            # keep the event's own sound, to measure it against the music later
            i0 = int(round(start * SR))
            if own_start is None:
                own, own_start = x * gain, i0
            else:
                lo = min(own_start, i0)
                hi = max(own_start + len(own), i0 + len(x))
                buf = np.zeros((hi - lo, 2), dtype=np.float32)
                buf[own_start - lo:own_start - lo + len(own)] += own
                buf[i0 - lo:i0 - lo + len(x)] += x * gain
                own, own_start = buf, lo
        if e.get("dip") and kind != "voice":
            dips.append((moment, e["dip"]))
        placed.append({"n": n_ev, "kind": kind, "t": moment, "files": files, "gain": float(e.get("gain", 0)),
                       "start": own_start, "sound": own})

    # duck the music under the voices, computed at 1 kHz then spread to samples
    d = spec.get("duck", {})
    depth, att, rel = float(d.get("db", -10)), float(d.get("attack", 0.06)), float(d.get("release", 0.3))
    if duck_spans and depth < 0:
        cr = 1000
        n = int(len(music.buf) / SR * cr) + 1
        env = np.zeros(n)
        for s0, s1 in duck_spans:
            env[max(0, int((s0 - 0.05) * cr)):int((s1 + 0.1) * cr)] = 1
        sm = np.zeros(n)
        y, ka, kr = 0.0, 1 / (att * cr), 1 / (rel * cr)
        for i in range(n):
            y += (env[i] - y) * (ka if env[i] > y else kr)
            sm[i] = y
        curve = np.interp(np.arange(len(music.buf)) / SR, np.arange(n) / cr, sm)
        music.buf *= (1 - curve * (1 - g(depth)))[:, None].astype(np.float32)

    # the music steps back under the marked hits: a drawn curve from the event times
    dp = spec.get("dip") or {}
    if dips:
        db = float(dp.get("db", -2))
        lo, hi = dp.get("band", [800, 5000])
        band_db = float(dp.get("bandDb", -6))
        a_s, h_s, r_s = float(dp.get("attack", 0.015)), float(dp.get("hold", 0.12)), float(dp.get("release", 0.4))
        tt = np.arange(len(music.buf)) / SR
        curve = np.zeros(len(tt))
        for moment, amount in dips:
            k = 1.0 if amount is True else float(amount)
            up = np.clip((tt - (moment - a_s)) / a_s, 0, 1)
            down = np.clip((tt - (moment + h_s)) / r_s, 0, 1)
            curve = np.maximum(curve, k * up * (0.5 + 0.5 * np.cos(np.pi * down)))
        mid = band(music.buf, lo, hi, order=4)
        rest = music.buf - mid
        music.buf = (rest * (1 - curve * (1 - g(db)))[:, None] + mid * (1 - curve * (1 - g(band_db)))[:, None]).astype(np.float32)

    # one room for every effect
    if room and np.abs(sends.buf).max() > 0:
        ir = room_ir(float(room.get("t60", 0.6)), float(room.get("predelay", 0.015)), int(room.get("seed", 1)))
        wet = convolve(sends.buf, ir)[: len(fx.buf)]
        fx.buf += band(wet, room.get("hp", 400), room.get("lp", 8000), order=4)

    n = int(dur * SR)
    return {"music": music.buf[:n], "voices": voices.buf[:n], "fx": fx.buf[:n], "placed": placed, "late": late,
            "duck_spans": len(duck_spans), "dips": len(dips), "dur": dur}


def loudness(x):
    """Integrated loudness, range and true peak of a float stereo array, by ffmpeg's EBU R128 meter."""
    with tempfile.TemporaryDirectory() as td:
        raw = os.path.join(td, "x.f32")
        x.astype(np.float32).tofile(raw)
        e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", raw,
                            "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    s = e[e.rfind("Summary"):]
    v = dict((k, float(val)) for k, val in re.findall(r"(I|LRA|Peak):\s+(-?[\d.]+)", s))
    if "I" not in v:
        sys.exit("could not measure the mix's loudness:\n" + e[-300:])
    return v["I"], v.get("LRA", 0.0), v.get("Peak", 0.0)


def limit(x, ceiling, look_ms=5, hold_ms=60, release_ms=120):
    """Hold the peaks under `ceiling` (linear). The gain is worked out per
    millisecond, is already down when a peak arrives, and comes back slowly, so
    only the few moments that would go over are touched. Returns the limited
    sound, the moments it held (seconds, dB) and the gain it applied per sample."""
    blk = SR // 1000
    env = np.abs(x).max(1)
    nb = -(-len(env) // blk)
    env = np.concatenate([env, np.zeros(nb * blk - len(env))]).reshape(nb, blk).max(1)
    need = np.minimum(1.0, ceiling / np.maximum(env, 1e-12))
    if need.min() >= 1.0:
        return x, [], np.ones(len(x))
    # the lowest gain needed from `hold` ms back to `look` ms ahead
    m = sliding_window_view(np.concatenate([np.ones(hold_ms), need, np.ones(look_ms)]), look_ms + hold_ms + 1).min(1)
    k = 1 - np.exp(-1 / release_ms)
    r = np.empty(nb)
    y = 1.0
    for i in range(nb):
        y = min(m[i], y + (1 - y) * k)
        r[i] = y
    # round the corners over 5 ms; the look-ahead and the hold are longer, so no peak slips through
    w = np.hanning(7)[1:-1]
    r = np.convolve(np.pad(r, 2, mode="edge"), w / w.sum(), mode="valid")
    gain = np.interp(np.arange(len(x)), np.arange(nb) * blk + blk / 2, r)
    hits = []
    low = r < 0.999
    edges = np.flatnonzero(np.diff(np.concatenate([[0], low.astype(int), [0]])))
    for i0, i1 in zip(edges[::2], edges[1::2]):
        j = i0 + int(np.argmin(r[i0:i1]))
        hits.append((j / 1000, 20 * np.log10(r[j])))
    return (x * gain[:, None]).astype(np.float32), hits, gain


def finish(mixed, I=-14.0, TP=-1.5):
    """Bring the mix to the loudness target with one fixed gain. Where that gain
    would push a peak over the ceiling, a limiter holds just that peak."""
    ceil_db = TP - ENCODE_ROOM
    L0, _, _ = loudness(mixed)
    gain = I - L0
    for _ in range(4):
        y, hits, curve = limit(mixed, g(ceil_db - 0.3 - gain))
        new = I - (loudness(y)[0] if hits else L0)
        if abs(new - gain) < 0.05:
            break
        gain = new
    y, hits, curve = limit(mixed, g(ceil_db - 0.3 - gain))
    total = curve * g(gain)
    out = mixed * total[:, None]
    Lf, lra, peak = loudness(out)
    if peak > ceil_db:  # a peak between the samples: come down by the excess
        k = g(ceil_db - peak - 0.05)
        total, out = total * k, out * k
        Lf, lra, peak = loudness(out)
    return out.astype(np.float32), {"in": L0, "gain": gain, "I": Lf, "LRA": lra, "TP": peak, "limited": hits,
                                    "curve": total}


def write_wav(path, x):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        raw = os.path.join(td, "raw.f32")
        x.astype(np.float32).tofile(raw)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", raw,
                        "-c:a", "pcm_s16le", path], check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("timeline")
    ap.add_argument("out", help="output WAV, 48 kHz stereo")
    ap.add_argument("--no-master", action="store_true", help="skip the loudness step (raw sum)")
    ap.add_argument("--stems", metavar="DIR", help="also write music.wav, voices.wav and fx.wav at the mix's final gain")
    ap.add_argument("--old-loudnorm", action="store_true",
                    help="the older loudness step (ffmpeg loudnorm; it turns hits down when the sum is hot)")
    a = ap.parse_args()
    spec = json.load(open(a.timeline, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(a.timeline))
    b = build(spec, base)
    dur = b["dur"]
    mixed = b["music"] + b["voices"] + b["fx"]
    L = spec.get("loudness", {})
    I, TP, LRA = float(L.get("I", -14)), float(L.get("TP", -1.5)), float(L.get("LRA", 11))
    n_ev = len(spec.get("events", []))
    stem_gain = 1.0
    tail = f"{dur}s, {n_ev} events, {b['duck_spans']} ducking spans, {b['dips']} dips"
    if a.no_master:
        write_wav(a.out, mixed)
        print(f"mixed {a.out}: {tail} (not normalised)")
    elif a.old_loudnorm:
        with tempfile.TemporaryDirectory() as td:
            raw = os.path.join(td, "raw.f32")
            mixed.astype(np.float32).tofile(raw)
            args = ["-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", raw]
            probe = subprocess.run(["ffmpeg", "-hide_banner", *args, "-af", f"loudnorm=I={I}:TP={TP}:LRA={LRA}:print_format=json",
                                    "-f", "null", "-"], capture_output=True, text=True).stderr
            js = json.loads(probe[probe.rindex("{"):probe.rindex("}") + 1])
            lf = (f"loudnorm=I={I}:TP={TP}:LRA={LRA}:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
                  f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
            os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
            subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-af", lf + f",aresample={SR}", "-c:a", "pcm_s16le", a.out],
                           check=True)
        print(f"mixed {a.out}: {tail}, input {js['input_i']} LUFS -> {I} (old loudnorm)")
        if float(js["input_tp"]) + (I - float(js["input_i"])) > TP:
            print("  WARNING: the sum was too hot for a fixed gain, so loudnorm rode the level and turned the loud moments down")
    else:
        out, info = finish(mixed, I, TP)
        write_wav(a.out, out)
        stem_gain = info["curve"][:, None]
        print(f"mixed {a.out}: {tail}, input {info['in']:.1f} LUFS -> {info['I']:.1f} LUFS, range {info['LRA']:.1f} LU, "
              f"true peak {info['TP']:.1f} dBFS")
        if info["limited"]:
            deep = min(info["limited"], key=lambda h: h[1])
            print(f"  limiter: {len(info['limited'])} moments held, the deepest {deep[1]:.1f} dB at {deep[0]:.2f}s")
            if deep[1] < -4:
                print(f"  WARNING: {deep[0]:.2f}s is {-deep[1]:.1f} dB over. Lower the effects there or dip the music, "
                      "or the hit will sound flattened")
    if a.stems:
        for name in ("music", "voices", "fx"):
            write_wav(os.path.join(a.stems, name + ".wav"), b[name] * stem_gain)
        print(f"  stems in {a.stems}" + ("" if isinstance(stem_gain, np.ndarray) else " (at the raw sum's level)"))
    if b["late"]:
        print("  note: these run past the end and were cut:", ", ".join(sorted(set(b["late"]))))


if __name__ == "__main__":
    main()
