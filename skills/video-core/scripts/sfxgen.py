#!/usr/bin/env python3
"""A free sound-effect kit, synthesized in numpy: no downloads, no licence
questions, the same files every time for the same seed. 48 kHz stereo WAVs,
peak -1 dBFS. Use it when there is no budget for generated effects, or to fill gaps.

The kit (file: what it is, how to place it with mix.py):
  key_soft.wav       a soft laptop key press: plastic tick, small body, a
                     bottom-out thock 18 ms later. align: onset
  key_hard.wav       a crisp mechanical key: bright click, spring ping, firm
                     bottom-out. align: onset
  tick.wav           a dry UI tick as text lands. align: onset
  pop.wav            a small round pop (a bubble), for a chip or icon
                     appearing. align: onset
  sub_hit.wav        a deep sub boom (110 -> 40 Hz) with a click on top, for a
                     cut or a word landing hard. align: onset
  impact.wav         the cinematic hit for the drop: sub boom, a noise crash
                     that darkens as it rings, a long tail. align: onset
  whoosh_short.wav   air sweeping past, 0.5 s, peaks at 0.3 s. align: peak
  whoosh_long.wav    a slower, deeper pass, 1.2 s, peaks at 0.8 s. align: peak
  whip.wav           a very fast whip-pan swish, left to right. align: peak
  riser.wav          2 s of noise and tone rising and brightening, stopping
                     dead at its loudest: put its peak ON the hit. align: peak
  reverse_swell.wav  a reversed cymbal sucking up into the next beat.
                     align: peak (its end)
  shimmer.wav        a bright sparkle of high bell grains, for a reveal or a
                     rewrite. align: onset
  glitch.wav         a digital stutter: chopped, crushed, held slices.
                     align: onset
  lock.wav           a metallic lock clunk with a latch click, for something
                     snapping into place. align: onset
  sting.wav          the logo sting: a low thump and a metallic ring that
                     decays for 3 s. align: onset

Usage:
  python3 sfxgen.py audio/sfx
  python3 sfxgen.py audio/sfx --only impact,riser,whoosh_short --seed 7
  python3 sfxgen.py audio/sfx --sheet audio/sfx/kit.png     # waveforms + spectrograms

Prints, per file: length, onset (first -30 dB), peak (10 ms envelope), peak
dBFS, attack (onset to peak), decay (peak to -30 dB) and the brightness
(spectral centroid, kHz) at the start, middle and end of the sound.
Synthesized sounds are clean but plain next to generated or recorded ones: layer them (an
impact plus a sub_hit), pitch them (mix.py "rate"), and keep them under the music.
Needs: python3, numpy (Pillow for --sheet).
"""
import argparse
import os
import sys
import wave

import numpy as np

SR = 48000
NAMES = ["key_soft", "key_hard", "tick", "pop", "sub_hit", "impact", "whoosh_short", "whoosh_long", "whip",
         "riser", "reverse_swell", "shimmer", "glitch", "lock", "sting"]


# ---------- building blocks

def tt(sec):
    return np.arange(int(round(sec * SR))) / SR


def lp(f, fc, order=2):
    return 1 / np.sqrt(1 + (f / np.maximum(fc, 1)) ** (2 * order))


def hp(f, fc, order=2):
    return 1 / np.sqrt(1 + (np.maximum(fc, 1) / np.maximum(f, 1e-3)) ** (2 * order))


def band(f, fc, octaves=1.0):
    return np.exp(-0.5 * (np.log2(np.maximum(f, 1) / fc) / (octaves / 2)) ** 2)


def ffilter(x, gain):
    """zero-phase filter of a whole one-shot; gain(f) -> magnitude per frequency"""
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(np.fft.rfft(x) * gain(f), n=len(x))


def noise_shaped(rng, sec, shape, n=1024, hop=256):
    """Noise whose spectrum changes over time: shape(t, f) gives the magnitude
    at time t (seconds) and frequency f (Hz). Random phase per frame, overlap-add."""
    N = int(round(sec * SR))
    F = N // hop + 2
    tf = np.clip(np.arange(F) * hop / SR, 0, sec)
    f = np.fft.rfftfreq(n, 1 / SR)
    mag = shape(tf[:, None], f[None, :])
    spec = mag * np.exp(1j * rng.uniform(0, 2 * np.pi, mag.shape))
    fr = np.fft.irfft(spec, n=n, axis=1) * np.hanning(n)
    out = np.zeros(F * hop + n)
    for i in range(F):
        out[i * hop:i * hop + n] += fr[i]
    return out[n // 2:n // 2 + N]


def tone(freq, t):
    """sine with a frequency that may change over time (array or number)"""
    f = np.broadcast_to(np.asarray(freq, dtype=float), t.shape)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def dec(t, tau):
    return np.exp(-np.maximum(t, 0) / tau) * (t >= 0)


def pan(x, p):
    """equal-power pan, p in -1 (left) .. 1 (right), p may be an array"""
    a = (np.asarray(p) + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1) * np.sqrt(2)


def wide(mono_l, mono_r, width=0.3):
    """two decorrelated takes -> stereo with a little width (0 = mono)"""
    mid = (mono_l + mono_r) / 2
    side = (mono_l - mono_r) / 2 * width
    return np.stack([mid + side, mid - side], 1)


def finish(x, fade_in=0.0005, fade_out=0.01, peak_db=-1.0):
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    x = x - x.mean(0)
    n_in, n_out = max(1, int(fade_in * SR)), max(1, int(fade_out * SR))
    x[:n_in] *= np.linspace(0, 1, n_in)[:, None]
    x[-n_out:] *= np.linspace(1, 0, n_out)[:, None]
    m = np.abs(x).max() + 1e-12
    return x / m * 10 ** (peak_db / 20)


# ---------- the kit

def key_soft(rng):
    t = tt(0.14)
    click = ffilter(rng.standard_normal(len(t)), lambda f: band(f, 3200, 1.4)) * dec(t, 0.0035)
    body = tone(310, t) * dec(t, 0.012) * 0.35
    s = t - 0.018
    thock = ffilter(rng.standard_normal(len(t)), lambda f: lp(f, 1400) * hp(f, 150)) * dec(s, 0.007) * 0.55
    x = click / (np.abs(click).max() + 1e-9) + body + thock / (np.abs(thock).max() + 1e-9) * 0.55
    return finish(wide(x, x + 0.08 * ffilter(rng.standard_normal(len(t)), lambda f: band(f, 3000)) * dec(t, 0.004), 0.25))


def key_hard(rng):
    t = tt(0.16)
    click = ffilter(rng.standard_normal(len(t)), lambda f: hp(f, 2200) * lp(f, 11000)) * dec(t, 0.0022)
    ping = tone(3150, t) * dec(t - 0.004, 0.03) * 0.06
    body = tone(420, t) * dec(t, 0.009) * 0.3
    s = t - 0.012
    bottom = ffilter(rng.standard_normal(len(t)), lambda f: lp(f, 2000) * hp(f, 120)) * dec(s, 0.006)
    x = click / (np.abs(click).max() + 1e-9) + ping + body + bottom / (np.abs(bottom).max() + 1e-9) * 0.7
    return finish(wide(x, x, 0.2))


def tick(rng):
    t = tt(0.1)
    blip = tone(2300, t) * dec(t, 0.016) + 0.4 * tone(4600, t) * dec(t, 0.007)
    click = ffilter(rng.standard_normal(len(t)), lambda f: hp(f, 4000)) * dec(t, 0.0015)
    return finish(blip + click / (np.abs(click).max() + 1e-9) * 0.5, fade_out=0.005)


def pop(rng):
    t = tt(0.2)
    f = 520 + 900 * np.exp(-t / 0.012)
    body = tone(f, t) * dec(t, 0.045)
    click = ffilter(rng.standard_normal(len(t)), lambda f_: band(f_, 2500, 2)) * dec(t, 0.002) * 0.15
    return finish(body + click / (np.abs(click).max() + 1e-9) * 0.25, fade_out=0.02)


def sub_hit(rng):
    t = tt(1.4)
    f = 40 + 70 * np.exp(-t / 0.06)
    body = np.tanh(1.8 * tone(f, t) * dec(t, 0.45)) / np.tanh(1.8)
    click = ffilter(rng.standard_normal(len(t)), lambda f_: hp(f_, 2500)) * dec(t, 0.004)
    x = body + click / (np.abs(click).max() + 1e-9) * 0.55
    return finish(x, fade_in=0.001, fade_out=0.05)


def impact(rng):
    sec = 3.2
    t = tt(sec)
    boom = np.tanh(2.2 * tone(34 + 60 * np.exp(-t / 0.07), t) * dec(t, 0.6)) / np.tanh(2.2)
    crash = [noise_shaped(rng, sec, lambda T, f: dec(T, 0.32) * hp(f, 1800) * lp(f, 4000 + 10000 * np.exp(-T / 0.25)))
             for _ in range(2)]
    tail = [noise_shaped(rng, sec, lambda T, f: dec(T, 1.1) * lp(f, 2600) * hp(f, 90) * 0.35) for _ in range(2)]
    metal = sum(a * tone(fr, t) * dec(t, d) for fr, a, d in ((347, 0.05, 0.9), (813, 0.04, 0.6), (1471, 0.03, 0.4)))
    click = ffilter(rng.standard_normal(len(t)), lambda f: hp(f, 3000)) * dec(t, 0.003)
    nz = lambda v: v / (np.abs(v).max() + 1e-9)
    l = boom + 0.7 * nz(crash[0]) + 0.45 * nz(tail[0]) + metal + 0.4 * nz(click)
    r = boom + 0.7 * nz(crash[1]) + 0.45 * nz(tail[1]) + metal + 0.4 * nz(click)
    return finish(np.stack([l, r], 1), fade_in=0.0005, fade_out=0.3)


def _whoosh(rng, sec, at, f0, f1, width_oct, rise, fall):
    def shape(T, f):
        p = np.clip(T / at, 0, 1)
        fc = f0 * (f1 / f0) ** p
        env = np.where(T < at, np.exp(-((T - at) / rise) ** 2), np.exp(-(T - at) / fall))
        return env * band(f, fc, width_oct) * (1 / np.sqrt(np.maximum(f, 50) / 1000))
    t = tt(sec)
    l, r = noise_shaped(rng, sec, shape), noise_shaped(rng, sec, shape)
    p = np.clip((t - at * 0.4) / (at * 1.2), 0, 1) * 1.2 - 0.6  # drifts left to right through the peak
    st = wide(l, r, 0.5)
    m = st.mean(1)
    return pan(m, p) * 0.7 + st * 0.3


def whoosh_short(rng):
    return finish(_whoosh(rng, 0.5, 0.3, 500, 2600, 1.6, 0.12, 0.06), fade_in=0.01, fade_out=0.05)


def whoosh_long(rng):
    return finish(_whoosh(rng, 1.2, 0.8, 300, 1800, 1.8, 0.3, 0.12), fade_in=0.02, fade_out=0.1)


def whip(rng):
    return finish(_whoosh(rng, 0.3, 0.12, 1400, 7000, 1.4, 0.05, 0.03), fade_in=0.004, fade_out=0.04)


def riser(rng):
    sec = 2.0
    t = tt(sec)
    p = t / sec

    def shape(T, f):
        q = T / sec
        return (q ** 2.4) * band(f, 300 * (8000 / 300) ** q, 2.2)
    l, r = noise_shaped(rng, sec, shape), noise_shaped(rng, sec, shape)
    nz = lambda v: v / (np.abs(v).max() + 1e-9)
    sweep = tone(150 * (6 ** p), t) * p ** 2.2 * 0.35 + tone(225 * (6 ** p), t) * p ** 2.2 * 0.2
    st = wide(nz(l) + sweep, nz(r) + sweep, 0.6)
    n = int(0.004 * SR)
    st[-n:] *= np.linspace(1, 0, n)[:, None]  # stops dead: the peak is the end
    return finish(st, fade_in=0.05, fade_out=0.002)


def reverse_swell(rng):
    sec = 1.5
    def shape(T, f):
        return dec(T, 0.45) * hp(f, 1200) * band(f, 4500 + 3000 * np.exp(-T / 0.3), 2.5) * (1 / np.sqrt(np.maximum(f, 200) / 1000))
    l, r = noise_shaped(rng, sec, shape)[::-1], noise_shaped(rng, sec, shape)[::-1]
    st = wide(l, r, 0.7)
    n = int(0.003 * SR)
    st[-n:] *= np.linspace(1, 0, n)[:, None]
    return finish(st, fade_in=0.02, fade_out=0.002)


def shimmer(rng):
    sec = 1.4
    t = tt(sec)
    out = np.zeros((len(t), 2))
    scale = [2093, 2349, 2637, 3136, 3520, 4186, 4699, 5274, 6272, 7040]
    for k in range(70):
        start = abs(rng.normal(0.18, 0.22))
        if start > sec - 0.2:
            continue
        fr = scale[rng.integers(len(scale))] * (1 + rng.normal(0, 0.002))
        s = t - start
        g = tone(fr, t) * dec(s, rng.uniform(0.05, 0.16)) * np.clip(s / 0.002, 0, 1) * rng.uniform(0.3, 1.0)
        out += pan(g, rng.uniform(-0.8, 0.8))
    air = [ffilter(rng.standard_normal(len(t)), lambda f: hp(f, 6000)) * dec(t - 0.05, 0.4) * 0.02 for _ in range(2)]
    out += np.stack(air, 1)
    return finish(out, fade_in=0.001, fade_out=0.1)


def glitch(rng):
    sec = 0.62
    t = tt(sec)
    src = (2 * ((t * 110) % 1) - 1) * 0.5 + np.sign(np.sin(2 * np.pi * 220 * t)) * 0.3 + rng.standard_normal(len(t)) * 0.25
    out = np.zeros(len(t))
    i = 0
    while i < len(t):
        n = int(rng.uniform(0.022, 0.06) * SR)
        kind = rng.integers(4)
        chunk = src[i:i + n].copy()
        if kind == 0:  # stutter: repeat a tiny grain
            g = max(64, int(rng.uniform(0.006, 0.015) * SR))
            chunk = np.resize(src[i:i + g], len(chunk))
        elif kind == 1:  # crush: fewer bits, sample-and-hold
            hold = int(rng.integers(3, 12))
            chunk = np.repeat(chunk[::hold], hold)[:len(chunk)]
            chunk = np.round(chunk * 6) / 6
        elif kind == 2:  # drop-out
            chunk *= 0.05
        out[i:i + len(chunk)] = chunk[:len(out) - i]
        i += n
    out = ffilter(out, lambda f: hp(f, 120))
    l = out
    r = np.roll(out, int(0.0007 * SR))
    return finish(np.stack([l, r], 1), fade_in=0.001, fade_out=0.01)


def lock(rng):
    t = tt(0.55)
    thud = tone(95 * (1 + 0.5 * np.exp(-t / 0.01)), t) * dec(t, 0.06)
    metal = sum(a * tone(fr, t) * dec(t, d) for fr, a, d in ((1210, 0.35, 0.09), (2870, 0.25, 0.07), (4130, 0.18, 0.05), (6020, 0.1, 0.03)))
    click = ffilter(rng.standard_normal(len(t)), lambda f: hp(f, 2500)) * dec(t, 0.002)
    s = t - 0.065
    latch = ffilter(rng.standard_normal(len(t)), lambda f: band(f, 4500, 1.2)) * dec(s, 0.0025)
    nz = lambda v: v / (np.abs(v).max() + 1e-9)
    x = thud + metal + 0.6 * nz(click) + 0.35 * nz(latch)
    return finish(wide(x, x + 0.05 * metal[::-1], 0.3), fade_out=0.05)


def sting(rng):
    sec = 3.6
    t = tt(sec)
    thump = np.tanh(1.6 * tone(40 + 22 * np.exp(-t / 0.09), t) * dec(t, 0.75)) / np.tanh(1.6)
    base = 523.25
    l = np.zeros(len(t))
    r = np.zeros(len(t))
    # bell-like (inharmonic) partials; width from a phase offset per side, not a
    # detune, so the ring does not wobble when played in mono on a phone
    for k, (ratio, a, d) in enumerate(((1.0, 0.22, 2.2), (2.76, 0.12, 1.5), (5.40, 0.07, 0.9), (8.93, 0.04, 0.6), (2.0, 0.08, 1.8))):
        ph = 2 * np.pi * base * ratio * t
        l += a * np.sin(ph + 0.5 + k) * dec(t, d)
        r += a * np.sin(ph - 0.5 + k) * dec(t, d)
    att = np.clip(t / 0.004, 0, 1)
    air = [ffilter(rng.standard_normal(len(t)), lambda f: hp(f, 5000)) * dec(t, 0.25) * 0.05 for _ in range(2)]
    return finish(np.stack([thump + (l + air[0]) * att, thump + (r + air[1]) * att], 1), fade_in=0.001, fade_out=0.4)


KIT = {n: globals()[n] for n in NAMES}


# ---------- measuring (the agent cannot hear)

def measure(x):
    m = np.abs(x).max(1)
    peak = m.max()
    on = int(np.argmax(m > peak * 10 ** (-30 / 20)))
    k = SR // 100
    env = np.convolve(m, np.ones(k) / k, mode="same")
    pk = int(np.argmax(env))
    after = np.where(env[pk:] < env[pk] * 10 ** (-30 / 20))[0]
    decay = after[0] / SR if len(after) else (len(m) - pk) / SR
    mono = x.mean(1)

    def centroid(a, b):
        seg = mono[a:b]
        if len(seg) < 256:
            return 0.0
        spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
        f = np.fft.rfftfreq(len(seg), 1 / SR)
        return float((spec * f).sum() / (spec.sum() + 1e-12)) / 1000
    live = np.where(env > env[pk] * 10 ** (-40 / 20))[0]
    a, b = (live[0], live[-1]) if len(live) else (0, len(m))
    thirds = np.linspace(a, b, 4).astype(int)
    cents = [centroid(thirds[i], thirds[i + 1]) for i in range(3)]
    return {"len": len(m) / SR, "onset": on / SR, "peak": pk / SR, "peak_db": 20 * np.log10(peak + 1e-12),
            "attack_ms": (pk - on) / SR * 1000, "decay": decay, "centroid": cents}


def write(path, x):
    pcm = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def sheet(items, out):
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        print("Pillow is missing: no sheet")
        return
    W, HW, HS, cols = 520, 70, 150, 3
    rows = (len(items) + cols - 1) // cols
    img = Image.new("RGB", (W * cols, (HW + HS + 22) * rows), "#111111")
    d = ImageDraw.Draw(img)
    fmin, fmax = 40, 20000
    for idx, (name, x) in enumerate(items):
        ox, oy = (idx % cols) * W, (idx // cols) * (HW + HS + 22)
        mono = x.mean(1)
        d.text((ox + 6, oy + 4), f"{name}  {len(mono) / SR:.2f}s", fill="#ffe14d")
        y0 = oy + 20
        cols_px = W - 12
        for c in range(cols_px):
            seg = mono[int(c * len(mono) / cols_px):int((c + 1) * len(mono) / cols_px) + 1]
            lo, hi = float(seg.min()), float(seg.max())
            d.line([(ox + 6 + c, y0 + HW / 2 - hi * HW / 2), (ox + 6 + c, y0 + HW / 2 - lo * HW / 2)], fill="#9ad1ff")
        n, hop = 1024, max(64, len(mono) // cols_px)
        pad = np.pad(mono, (n // 2, n))
        frames = np.array([pad[i:i + n] * np.hanning(n) for i in range(0, len(mono), hop)])
        S = 20 * np.log10(np.abs(np.fft.rfft(frames, axis=1)) + 1e-9)
        S = np.clip((S - (S.max() - 70)) / 70, 0, 1)
        f = np.fft.rfftfreq(n, 1 / SR)
        rows_f = np.geomspace(fmin, fmax, HS)
        bins = np.clip(np.searchsorted(f, rows_f), 0, len(f) - 1)
        Z = S[:, bins].T[::-1]
        Z = np.array(Image.fromarray((Z * 255).astype(np.uint8)).resize((cols_px, HS)))
        v = Z.astype(float) / 255
        rgb = np.stack([np.clip(v * 1.6, 0, 1), np.clip(v * 1.6 - 0.5, 0, 1), np.clip(v * 0.8 - 0.2 + 0.25 * (1 - v) * v * 4, 0, 1)], 2)
        img.paste(Image.fromarray((rgb * 255).astype(np.uint8)), (ox + 6, y0 + HW + 2))
        for hz, lab in ((100, "100"), (1000, "1k"), (10000, "10k")):
            yy = y0 + HW + 2 + int((1 - np.log(hz / fmin) / np.log(fmax / fmin)) * HS)
            d.text((ox + W - 30, yy - 6), lab, fill="#888888")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    img.save(out)
    print("sheet:", out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("outdir")
    ap.add_argument("--only", help="comma-separated names from the kit")
    ap.add_argument("--seed", type=int, default=1, help="same seed, same files (default 1)")
    ap.add_argument("--sheet", help="also write a PNG of every waveform and spectrogram")
    a = ap.parse_args()
    names = NAMES
    if a.only:
        names = [n.strip().removesuffix(".wav") for n in a.only.split(",") if n.strip()]
        bad = [n for n in names if n not in KIT]
        if bad:
            sys.exit(f"unknown: {', '.join(bad)}. The kit: {', '.join(NAMES)}")
    os.makedirs(a.outdir, exist_ok=True)
    items = []
    for name in names:
        rng = np.random.default_rng([a.seed, NAMES.index(name)])
        x = KIT[name](rng)
        path = os.path.join(a.outdir, name + ".wav")
        write(path, x)
        m = measure(x)
        c = m["centroid"]
        print(f"{name + '.wav':20s} len {m['len']:4.2f}s  onset {m['onset']:5.3f}s  peak {m['peak']:5.3f}s  {m['peak_db']:5.1f} dBFS  "
              f"attack {m['attack_ms']:5.0f} ms  decay {m['decay']:4.2f}s  bright {c[0]:4.1f}>{c[1]:4.1f}>{c[2]:4.1f} kHz")
        items.append((name, x))
    if a.sheet:
        sheet(items, a.sheet)


if __name__ == "__main__":
    main()
