"""Procedural music bed + SFX keyed to the VO word cues -> audio/music.wav, audio/sfx.wav (48 kHz stereo)."""
import json
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

ROOT = "/home/user/Saianu/qr_upi_reel"
TL = json.load(open(f"{ROOT}/build/web/timeline.json"))
SR = 48000
T = TL["total"]
N = int(T * SR) + SR
rs = np.random.default_rng(7)
B = TL["beats"]


def cue(k, key, nth=0, fb=None):
    hits = [t for w, t in B[k]["words"] if key in w]
    return hits[nth] if len(hits) > nth else (B[k]["vo"] + fb if fb is not None else B[k]["s"])


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "bandpass", fs=SR, output="sos"), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, "lowpass", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, "highpass", fs=SR, output="sos"), x)


def env(n, a, d):
    e = np.ones(n)
    na, nd = int(a * SR), int(d * SR)
    e[:na] = np.linspace(0, 1, na) if na else 1
    if nd:
        e[-nd:] *= np.linspace(1, 0, nd) ** 2
    return e


L = np.zeros((N, 2))


def put(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i + len(sig) <= 0:
        return
    s = sig[: N - i] * gain
    if s.ndim == 1:
        s = np.stack([s * (1 - max(pan, 0)), s * (1 + min(pan, 0))], 1)
    L[i : i + len(s)] += s


def tone(f, d, a=0.005, rel=None, harm=(1,), decay=6.0):
    t = np.arange(int(d * SR)) / SR
    s = sum(np.sin(2 * np.pi * f * h * t) / (i + 1) for i, h in enumerate(harm))
    return s * np.exp(-t * decay) * env(len(t), a, rel or d * 0.3)


def noise(d):
    return rs.standard_normal(int(d * SR))


# ---------------------------------------------------------------- SFX
s0, s1, s2, s3, s4, s5 = [b["s"] for b in B]
# rain ambience on street / security / cylinder beats; low city hum on network beats
rain = hp(noise(T + 1), 900) * 0.05 + bp(noise(T + 1), 200, 900) * 0.04
drops = np.zeros_like(rain)
for _ in range(int(T * 25)):
    i = rs.integers(0, len(drops) - 2000)
    drops[i : i + 600] += tone(2500 + rs.random() * 3000, 600 / SR, decay=200)[:600] * rs.random() * 0.15
rain = rain + drops
rg = np.zeros(len(rain))
tt = np.arange(len(rain)) / SR
net_in, net_out = s2, s4
rg = np.where((tt < net_in) | (tt > net_out), 1.0, 0.12)
rg = lp(rg, 2.0, 1)
put(np.stack([rain * rg, np.roll(rain, 2400) * rg], 1), 0, 0.9)
# tea stall: bike pass + splash
tB = s0 + 1.2
put(lp(noise(2.5), 500) * env(int(2.5 * SR), 1.0, 1.2) * 0.5, tB - 0.8, 0.8, pan=-0.3)
put(hp(noise(0.8), 1500) * env(int(0.8 * SR), 0.01, 0.7) * 0.35, tB + 0.5, 1.0, pan=0.2)
# scan beep, PIN taps, success chime
put(tone(1850, 0.18, harm=(1, 2), decay=12), cue(0, "స్కాన్") + 0.35, 0.35)
for i in range(4):
    put(tone(900 + 60 * i, 0.06, decay=60) + lp(noise(0.06), 3000) * 0.3 * env(int(0.06 * SR), 0.001, 0.05), cue(0, "PIN") + 0.1 + i * 0.16, 0.3)
for j, f in enumerate([1046.5, 1318.5, 1568.0]):
    put(tone(f, 0.9, harm=(1, 2, 3), decay=4), cue(0, "టిక్") - 0.1 + j * 0.09, 0.18)
# decoder: data shimmer when modules lift, typing ticks per panel
sh = bp(noise(2.5), 3000, 9000) * env(int(2.5 * SR), 0.6, 1.5) * 0.3
put(sh, cue(1, "టెక్స్ట్", fb=6), 0.6)
for key in ["లింక్", "UPI", "పేరు", "కరెన్సీ", "అమౌంట్"]:
    t0 = cue(1, key, fb=10)
    for i in range(6):
        put(tone(2200 + rs.random() * 600, 0.03, decay=120), t0 + i * 0.045, 0.12)
    put(tone(660, 0.4, harm=(1, 2), decay=8), t0, 0.08)


def whoosh(d=0.9, lo=300, hi=3000):
    n = int(d * SR)
    t = np.linspace(0, 1, n)
    x = noise(d)
    y = np.zeros(n)
    for a in range(0, n, 2400):  # swept band
        c = lo + (hi - lo) * (t[a] ** 0.7)
        seg = bp(x[a : a + 2400 + 600], c * 0.6, min(c * 1.6, SR / 2 - 100))[: len(x[a : a + 2400])]
        y[a : a + len(seg)] += seg
    return y * np.sin(np.pi * t) ** 1.5


def boom(d=1.2, f=55):
    t = np.arange(int(d * SR)) / SR
    return np.sin(2 * np.pi * f * t * (1 + 0.6 * np.exp(-t * 8))) * np.exp(-t * 3.5) + lp(noise(d), 180) * np.exp(-t * 10) * 0.4


c = lambda k, f, nth=0: cue(2, k, nth, fb=f)
segs = [(c("ఎన్‌క్రిప్ట్", 6) + 0.6, c("యాప్", 8.5)), (c("యాప్", 8.5) + 0.35, c("NPCI", 9.4)), (c("NPCI", 11.8, 1) + 0.2, c("బ్యాంకుకు", 13.1)),
        (c("వెంటనే", 18), c("NPCI", 18.6, 2) + 0.35), (c("NPCI", 18.6, 2) + 0.5, c("బ్యాంకుకు", 20, 1)), (c("క్రెడిట్", 22.7) + 0.4, B[2]["e"])]
put(tone(220, 1.2, harm=(1, 1.5, 2), decay=2.5) * 0.5 + bp(noise(1.2), 2000, 6000) * 0.1 * np.exp(-np.arange(int(1.2 * SR)) / SR * 5), c("ఎన్‌క్రిప్ట్", 6), 0.35)  # lock clack
for i, (a, b) in enumerate(segs):
    d = max(0.4, b - a)
    w = whoosh(d)
    put(np.stack([w, np.roll(w, 300)], 1), a, 0.55)
    put(boom(), b, 0.45)
    put(tone(880 if i < 5 else 1320, 0.6, harm=(1, 2), decay=6), b, 0.12)
put(tone(330, 0.5, harm=(1, 3), decay=5), c("డెబిట్", 17), 0.2)
for j, f in enumerate([880, 1108.7, 1318.5]):
    put(tone(f, 0.9, harm=(1, 2), decay=4), c("క్రెడిట్", 22.7) + j * 0.08, 0.15)
# settlement: soundbox voice-chime, twist hit, ledger ticks, swarm rush, vault thud
put(tone(1318.5, 0.5, harm=(1, 2), decay=5), cue(3, "స్పీకర్", fb=2.4) + 0.3, 0.2)
put(boom(2.0, 42) * 1.2, cue(3, "ట్విస్ట్", fb=6.5), 0.7)
put(bp(noise(1.5), 80, 400) * env(int(1.5 * SR), 0.01, 1.2), cue(3, "ట్విస్ట్", fb=6.5), 0.5)
tl = cue(3, "లెడ్జర్లలో", fb=12.6)
for i in range(24):
    put(tone(1500 + (i % 3) * 200, 0.03, decay=150), tl + i / 6, 0.09, pan=0.5 if i % 2 else -0.5)
tk = cue(3, "లక్షల", fb=17)
sw = bp(noise(5.5), 500, 6000) * env(int(5.5 * SR), 2.0, 2.5) * 0.35
put(np.stack([sw, np.roll(sw, 800)], 1), tk - 0.5, 0.6)
put(boom(2.5, 38), cue(3, "RBI", fb=23.3), 0.7)
put(tone(196, 2.5, harm=(1, 2, 3, 4), decay=1.2), cue(3, "RBI", fb=23.3), 0.12)
# security: shield power-up, chain links, lock snap, threat zaps, warning stinger
up = np.arange(int(2 * SR)) / SR
put(np.sin(2 * np.pi * (80 + 160 * up) * up) * env(len(up), 1.2, 0.6) * 0.5, cue(4, "సేఫేనా", fb=2) - 0.3, 0.4)
put(np.sin(2 * np.pi * 110 * np.arange(int((B[4]["e"] - s4) * SR)) / SR) * 0.05 * (1 + 0.3 * np.sin(np.arange(int((B[4]["e"] - s4) * SR)) / SR * 2 * np.pi * 0.5)), s4 + 2, 0.5)
td = cue(4, "డివైస్", fb=5)
for i in range(8):
    put(tone(2600, 0.05, harm=(1, 1.5), decay=80), td + i * 0.1, 0.14)
put(np.pad(lp(noise(0.08), 4000) * env(int(0.08 * SR), 0.001, 0.07), (0, 3360)) + tone(1400, 0.15, decay=30), cue(4, "PIN", fb=11) + 1.0, 0.45)
for j, f in enumerate([523.3, 659.3, 784]):
    put(tone(f, 0.8, harm=(1, 2), decay=4), cue(4, "ID", fb=17) + j * 0.07, 0.13)
for k in range(int((B[4]["e"] - td) * 1.6)):
    t0 = td + k / 1.6 + rs.random() * 0.3
    put(bp(noise(0.12), 1500, 7000) * np.exp(-np.arange(int(0.12 * SR)) / SR * 30), t0, 0.12, pan=rs.random() * 1.2 - 0.6)
tw = cue(4, "తీసుకోవడానికి", fb=22)
put(tone(146.8, 2.5, harm=(1, 1.19, 1.5), decay=1.0), tw, 0.25)
put(boom(1.8, 45), cue(4, "అడిగితే", fb=25), 0.55)
# cylinder: bulb flicker ticks, hiss from valve
for i, dt in enumerate([0.2, 0.32, 0.5, 0.62]):
    put(hp(noise(0.03), 2000) * 0.5, s5 + dt, 0.3)
hs = hp(noise(20), 2500) * 0.12
hs *= 0.6 + 0.4 * np.sin(np.arange(len(hs)) / SR * 2 * np.pi * 0.4) ** 2
put(np.stack([hs, np.roll(hs, 500)], 1) * env(len(hs), 1.5, 3)[:, None], s5 + 3, 0.45)
# beat-change transitions
for b in B[1:]:
    w = whoosh(1.0, 200, 5000)
    put(np.stack([w, w[::-1]], 1), b["s"] - 0.6, 0.35)
sfx = L / max(1e-6, np.abs(L).max()) * 0.9
wavfile.write(f"{ROOT}/audio/sfx.wav", SR, (sfx * 32767).astype(np.int16))

# ---------------------------------------------------------------- music: D-minor pulse bed, brighter in the outro
M = np.zeros((N, 2))
t = np.arange(N) / SR
chords = [[146.83, 174.61, 220.0], [116.54, 146.83, 174.61], [130.81, 164.81, 196.0], [110.0, 138.59, 164.81]]  # Dm Bb C A
bar = 60 / 92 * 4
pad = np.zeros(N)
for i in range(int(T / bar) + 1):
    ch = chords[i % 4]
    a, b = int(i * bar * SR), int(min(N, (i + 1) * bar * SR + SR))
    tt2 = np.arange(b - a) / SR
    seg = sum(np.sin(2 * np.pi * f * tt2 + np.sin(2 * np.pi * 0.3 * tt2) * 0.4) + 0.3 * np.sin(2 * np.pi * f * 2.003 * tt2) for f in ch)
    seg *= env(b - a, 0.8, 1.2)
    pad[a:b] += seg * 0.12
pad = lp(pad, 1800)
# arpeggio pulses (16ths) during explanation beats
arp = np.zeros(N)
step = 60 / 92 / 4
for k in range(int(T / step)):
    t0 = k * step
    if t0 < s1 - 2:
        continue
    ch = chords[int(t0 / bar) % 4]
    f = ch[[0, 1, 2, 1][k % 4]] * (2 if k % 8 < 4 else 4)
    n = int(0.18 * SR)
    i = int(t0 * SR)
    if i + n < N:
        arp[i : i + n] += np.sin(2 * np.pi * f * np.arange(n) / SR) * np.exp(-np.arange(n) / SR * 18) * 0.08
arp = lp(arp, 4000)
# sub pulse on beats
kick = np.zeros(N)
for k in range(int(T / (60 / 92))):
    t0 = k * 60 / 92
    if t0 < s1 or (s3 + 6 < t0 < s3 + 7.5):
        continue
    n = int(0.3 * SR)
    i = int(t0 * SR)
    if i + n < N:
        tt2 = np.arange(n) / SR
        kick[i : i + n] += np.sin(2 * np.pi * 50 * tt2 * (1 + np.exp(-tt2 * 30))) * np.exp(-tt2 * 9) * 0.25
lvl = np.interp(t, [0, s1 - 1, s1 + 1, s5, s5 + 2, T], [0.55, 0.6, 1.0, 1.0, 1.15, 1.15])
mono = (pad + arp * np.clip((t - s1 + 2) / 2, 0, 1) + kick) * lvl
M[:, 0] = mono + np.roll(arp, 900) * 0.4
M[:, 1] = mono + np.roll(arp, 1700) * 0.4
M *= np.clip(t / 2.0, 0, 1)[:, None]
M = M / np.abs(M).max() * 0.85
wavfile.write(f"{ROOT}/audio/music.wav", SR, (M * 32767).astype(np.int16))
print("sfx + music written", round(T, 2))
