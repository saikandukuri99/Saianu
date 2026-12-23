"""Bright storybook score: marimba melody over a plucked-guitar groove, soft bass and light shaker; warm swell at the close.
Also writes sfx_chop.wav (machete hits synced to the chop animation)."""
import math
import wave
import numpy as np
import bamboo as D

SR = 48000
DUR = D.TOTAL + 0.5
N = int(SR * DUR)
L = np.zeros(N)
R = np.zeros(N)
rng = np.random.default_rng(5)


def mtof(m):
    return 440 * 2 ** ((m - 69) / 12)


def add(sig, t0, pan=0.0, gain=1.0, buf=None):
    Lb, Rb = buf if buf else (L, R)
    i = int(t0 * SR)
    if i >= len(Lb) or i < 0:
        return
    sig = sig[:len(Lb) - i] * gain
    Lb[i:i + len(sig)] += sig * (1 - pan)
    Rb[i:i + len(sig)] += sig * (1 + pan)


def marimba(f, dur=0.9):
    t = np.arange(int(dur * SR)) / SR
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 6) + 0.35 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 22)
    return s * np.minimum(1, t / 0.002) * 0.12


def pluck(f, dur=0.8):
    n = int(dur * SR)
    p = int(SR / f)
    buf = rng.uniform(-1, 1, p)
    out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.996
    return out * 0.07


def bass(f, dur=0.45):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 4) * np.minimum(1, t / 0.01) * 0.16


def pad(freqs, dur, att=1.5, rel=2.0):
    t = np.arange(int(dur * SR)) / SR
    s = sum(np.sin(2 * np.pi * f * 2 ** (d / 12) * t + rng.uniform(0, 6)) for f in freqs for d in (-0.1, 0.1))
    return s * np.minimum(1, t / att) * np.minimum(1, np.maximum(0, (dur - t) / rel)) * 0.018


def shaker(dur=0.08):
    t = np.arange(int(dur * SR)) / SR
    return np.convolve(rng.normal(0, 1, len(t)), np.ones(6) / 6, "same") * np.exp(-t * 50) * 0.03


# C - G - Am - F, 2 s per chord (120 bpm, 4 beats)
CH = [[48, 60, 64, 67], [43, 59, 62, 67], [45, 60, 64, 69], [41, 60, 65, 69]]
MEL = [[76, None, 79, 76, 74, None, 72, 74], [74, None, 71, 74, 79, None, 74, None],
       [72, None, 76, 72, 69, None, 72, 76], [77, None, 76, 74, 72, None, None, None]]
beat = 0.5
bar = 4 * beat
k = 0
t = 0.0
while t < DUR:
    ch = CH[k % 4]
    add(pad([mtof(m) for m in ch[1:]], bar + 2.0), t)
    for j in range(4):
        add(bass(mtof(ch[0] if j % 2 == 0 else ch[0] + 7)), t + j * beat, gain=0.9 if j % 2 == 0 else 0.6)
    pat = [ch[1], ch[2], ch[3], ch[2], ch[1] + 12, ch[3], ch[2], ch[3]]
    for j, m in enumerate(pat):
        add(pluck(mtof(m)), t + j * beat / 2 + rng.uniform(0, 0.01), pan=0.35 * (1 if j % 2 else -1), gain=0.9)
    if t > 3.0 and k % 8 < 6:  # melody comes and goes so it never fights the voice
        for j, m in enumerate(MEL[k % 4]):
            if m:
                add(marimba(mtof(m)), t + j * beat / 2, pan=0.15, gain=0.55)
    for j in range(8):
        add(shaker(), t + j * beat / 2, pan=0.4 if j % 2 else -0.4, gain=1.0 if j % 2 else 0.5)
    t += bar
    k += 1
# warm close swell
st = D.SCENES[5][1] + 2.0
add(pad([mtof(m) for m in (60, 64, 67, 72, 76)], DUR - st, 3.0, 3.0) * 1.8, st)
mx = np.max(np.abs(np.c_[L, R]))
out = np.c_[L, R] / mx * 0.8
fade = np.minimum(1, np.arange(N) / (SR * 1.0)) * np.minimum(1, (N - np.arange(N)) / (SR * 2.5))
out *= fade[:, None]


def wav(path, arr):
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(arr, -1, 1) * 32767).astype(np.int16).tobytes())


wav(f"{D.ROOT}/audio/music.wav", out)

# machete hits: same phase formula as the chop pose in toon.py (u*2*pi*0.9 + seed); hit where k**2.2 crosses 0.92
CL, CR = np.zeros(N), np.zeros(N)
t0 = D.SCENES[1][1]
prev = False
for f in range(int(D.CUT_T * 240)):
    lt = f / 240
    kk = 0.5 - 0.5 * math.cos(lt * 2 * math.pi * 0.9 + D.CUTTER.seed)
    hit = kk ** 2.2 > 0.92
    if hit and not prev and 0.6 < lt < 3.9:
        tt = np.arange(int(0.25 * SR)) / SR
        s = (rng.normal(0, 1, len(tt)) * np.exp(-tt * 40) * 0.5 + np.sin(2 * np.pi * 180 * tt) * np.exp(-tt * 25) * 0.6
             + np.sin(2 * np.pi * 900 * tt) * np.exp(-tt * 30) * 0.2)
        add(s * 0.5, t0 + lt, buf=(CL, CR))
    prev = hit
# creak + thump when the culm falls
tt = np.arange(int(1.4 * SR)) / SR
creak = np.sin(2 * np.pi * (90 + 40 * tt) * tt + 3 * np.sin(2 * np.pi * 7 * tt)) * np.minimum(1, tt / 0.2) * np.exp(-tt * 1.5) * 0.15
add(creak, t0 + 3.9, buf=(CL, CR))
tt = np.arange(int(0.6 * SR)) / SR
add((np.sin(2 * np.pi * 60 * tt) + rng.normal(0, 0.4, len(tt))) * np.exp(-tt * 9) * 0.5, t0 + 5.35, buf=(CL, CR))
wav(f"{D.ROOT}/audio/sfx_chop.wav", np.c_[CL, CR])
print("music written", DUR)
