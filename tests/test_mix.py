#!/usr/bin/env python3
"""Checks for mix.py on made-up signals: the pitch of a 44.1 kHz file, the
loudness step and its limiter, the shared room, the music dip, and layers.
Nothing is played. Run it after changing mix.py:

  python3 tests/test_mix.py        (from the repo root)
"""
import sys, os, json, subprocess, tempfile, numpy as np
SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "video-core", "scripts")
sys.path.insert(0, SCRIPTS)
W = tempfile.mkdtemp(prefix="mixtest-")
import mix
SR = mix.SR
def wav(path, x, sr=SR):
    raw = path + ".f32"; np.asarray(x, np.float32).tofile(raw)
    ch = 1 if x.ndim == 1 else 2
    subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(sr),"-ac",str(ch),"-i",raw,"-c:a","pcm_s16le",path],check=True); os.remove(raw)
def db(v): return 20*np.log10(max(v,1e-12))
def rms(x): return float(np.sqrt(np.mean(np.square(x, dtype=np.float64))))
ok = True
def check(name, cond, detail):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name + ": " + detail)

# 2. rate on a 44.1 kHz source
t = np.arange(44100)/44100; wav(f"{W}/tone441.wav", 0.5*np.sin(2*np.pi*1000*t), 44100)
x = mix.load(f"{W}/tone441.wav", 0.9)[:, 0]
f = np.fft.rfftfreq(len(x), 1/SR)[np.argmax(np.abs(np.fft.rfft(x)))]
check("rate on 44.1 kHz file", abs(f-900) < 2, f"1000 Hz at rate 0.9 -> {f:.1f} Hz")

# 3. limiter and loudness
rng = np.random.default_rng(3)
n = 10*SR; tt = np.arange(n)/SR
bed = 0.08*rng.standard_normal((n,2)); bed = mix.band(bed.astype(np.float32), 60, 6000)
for hit in (2.0, 5.0, 5.03, 8.0):
    i = int(hit*SR); k = np.arange(4000)
    bed[i:i+4000] += (0.42*np.exp(-k/900)*np.sin(2*np.pi*90*k/SR))[:,None]
out, info = mix.finish(bed.astype(np.float32), -14.0, -1.5)
curve = info["curve"]; flat = np.abs(20*np.log10(curve/curve.max())) < 0.1
check("loudness target", abs(info["I"]+14) < 0.25, f"I {info['I']:.2f} LUFS, true peak {info['TP']:.2f} dBFS, {len(info['limited'])} moments held")
check("true peak under ceiling", info["TP"] <= -2.0 + 1e-6, f"{info['TP']:.2f} <= -2.0")
deep = min(h[1] for h in info['limited'])
check("only the peaks are touched", flat.mean() > 0.8, f"{flat.mean()*100:.1f}% of the mix within 0.1 dB of one fixed gain; deepest hold {deep:.1f} dB")
check("no overshoot", np.abs(out).max() <= mix.g(-2.0)+1e-4, f"sample peak {db(np.abs(out).max()):.2f} dBFS")
dg = np.abs(np.diff(20*np.log10(curve)))*SR/1000
check("gain moves smoothly", dg.max() < 3.0, f"fastest gain change {dg.max():.2f} dB per ms")

# 4. the room
click = np.zeros((SR//2,2), np.float32); click[100] = 0.8; wav(f"{W}/click.wav", click)
spec = {"duration": 3.0, "events": [{"at": 1.0, "kind": "sfx", "file": "click.wav", "align": "peak"}],
        "room": {"t60": 0.6, "predelay": 0.015, "send": -12, "hp": 400, "lp": 8000}}
dry = mix.build({**spec, "room": None}, W)["fx"]; wetmix = mix.build(spec, W)["fx"]; wet = wetmix - dry
i0 = int(1.0*SR)
e_dry = float((dry.astype(np.float64)**2).sum()); e_wet = float((wet.astype(np.float64)**2).sum())
check("room level", abs(10*np.log10(e_wet/e_dry) + 12) < 4.5, f"reverb energy {10*np.log10(e_wet/e_dry):.1f} dB against the dry click (send -12, before the return's filters)")
first = np.flatnonzero(np.abs(wet).max(1) > np.abs(wet).max()*0.02)[0]
check("pre-delay", abs((first-i0)/SR - 0.015) < 0.006, f"reverb starts {(first-i0)/SR*1000:.1f} ms after the click")
seg = wet[i0+int(0.02*SR):i0+int(0.75*SR)].astype(np.float64)
blk = SR//100; e = (seg[:len(seg)//blk*blk]**2).reshape(-1, blk, 2).sum((1,2))
lv = 10*np.log10(e+1e-20); keep = lv > lv.max()-35
slope = np.polyfit(np.arange(len(lv))[keep]*0.01, lv[keep], 1)[0]
check("decay time", 0.35 < -60/slope < 0.75, f"measured T60 {-60/slope:.2f} s (asked 0.6; the highs are set to die sooner)")
P = np.abs(np.fft.rfft(seg.mean(1)))**2; fr = np.fft.rfftfreq(len(seg), 1/SR)
sh = lambda a,b: P[(fr>=a)&(fr<b)].sum()/P.sum()*100
check("return is band-limited", sh(0,200) < 2 and sh(12000,24000) < 3, f"under 200 Hz {sh(0,200):.2f}%, over 12 kHz {sh(12000,24000):.2f}%")
c = np.corrcoef(seg[:,0], seg[:,1])[0,1]
check("left and right differ", abs(c) < 0.3, f"L/R correlation {c:.2f}")
tail_end = np.abs(wet[i0+int(1.2*SR):]).max()
check("tail ends", tail_end < np.abs(wet).max()*0.003, f"1.2 s later the reverb is {db(tail_end/np.abs(wet).max()):.0f} dB down")
# a bass sound stays dry on its own
k = np.arange(SR//4); boom = (0.8*np.exp(-k/3000)*np.sin(2*np.pi*70*k/SR)).astype(np.float32); wav(f"{W}/boom.wav", np.stack([boom,boom],1))
sb = {**spec, "events": [{"at": 1.0, "kind": "sfx", "file": "boom.wav", "align": "onset"}]}
d2 = mix.build({**sb, "room": None}, W)["fx"]; w2 = mix.build(sb, W)["fx"]
check("bass stays out of the room", np.abs(w2-d2).max() < 1e-7, "a 70 Hz boom gets no reverb")

# 5. the dip
noise = (0.1*rng.standard_normal((6*SR,2))).astype(np.float32); wav(f"{W}/noise.wav", noise)
sd = {"duration": 6.0, "music": {"file": "noise.wav", "gain": 0, "fadeIn": 0.001},
      "events": [{"at": 3.0, "kind": "sfx", "file": "click.wav", "align": "peak", "dip": True}],
      "dip": {"db": -2, "band": [800, 5000], "bandDb": -6, "attack": 0.015, "hold": 0.12, "release": 0.4}}
m1 = mix.build(sd, W)["music"]; m0 = mix.build({**sd, "events": [{**sd["events"][0], "dip": False}]}, W)["music"]
def lvl(x, a, b, lo, hi):
    seg = x[int(a*SR):int(b*SR), 0].astype(np.float64); P = np.abs(np.fft.rfft(seg*np.hanning(len(seg))))**2
    fr = np.fft.rfftfreq(len(seg), 1/SR); return float(np.sqrt(P[(fr >= (lo or 0)) & (fr < (hi or 24000))].sum()))
inb = db(lvl(m1,3.01,3.11,1500,3500)/lvl(m0,3.01,3.11,1500,3500)); outb = db(lvl(m1,3.01,3.11,None,250)/lvl(m0,3.01,3.11,None,250))
before = db(rms(m1[int(2.0*SR):int(2.9*SR)])/rms(m0[int(2.0*SR):int(2.9*SR)])); after = db(rms(m1[int(3.7*SR):int(4.5*SR)])/rms(m0[int(3.7*SR):int(4.5*SR)]))
check("dip depth in the band", abs(inb+6) < 0.7, f"{inb:.1f} dB at 1.5 to 3.5 kHz (asked -6)")
check("dip depth elsewhere", abs(outb+2) < 0.7, f"{outb:.1f} dB under 250 Hz (asked -2)")
check("music untouched away from the hit", abs(before) < 0.01 and abs(after) < 0.05, f"{before:.2f} dB before, {after:.2f} dB after")

# 6. layers land together
tick = np.zeros((2000,2), np.float32); tick[700] = 0.5; wav(f"{W}/tick.wav", tick)
sl = {"duration": 3.0, "events": [{"at": 1.5, "kind": "sfx", "file": "click.wav", "align": "peak", "gain": -3,
       "layers": [{"file": "tick.wav", "gain": -6}]}]}
b = mix.build(sl, W); fx = b["fx"]; pk = np.flatnonzero(np.abs(fx).max(1) > 0.01)
check("layers land on one moment", len(pk) <= 2 and abs(pk[0]/SR-1.5) < 0.006, f"energy at {pk[0]/SR:.4f} s only")
want = 0.8*mix.g(-3) + 0.5*mix.g(-9)
check("layer gain adds to the event's", abs(np.abs(fx).max()-want) < 0.01, f"peak {np.abs(fx).max():.3f}, expected {want:.3f}")
check("event keeps its own sound for measuring", b["placed"][0]["sound"].shape[0] > 0 and len(b["placed"][0]["files"]) == 2, str(b["placed"][0]["files"]))
import shutil; shutil.rmtree(W, ignore_errors=True)
print("ALL PASS" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
