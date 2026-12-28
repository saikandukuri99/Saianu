"""Warm village score (flute melody over plucked strings, soft bass, light frame-drum) + SFX bed
(fire crackle, digging thuds, water, crisp peel) synced to comp.py's shot list -> audio/music.wav, audio/sfx.wav"""
import wave

import numpy as np
import comp as D

SR = 48000
DUR = D.TOTAL + 0.5
N = int(SR * DUR)
rng = np.random.default_rng(7)
L, R = np.zeros(N), np.zeros(N)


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


def flute(f, dur):
    t = np.arange(int(dur * SR)) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / 0.4)
    ph = 2 * np.pi * f * np.cumsum(vib) / SR
    s = np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
    breath = np.convolve(rng.normal(0, 1, len(t)), np.ones(12) / 12, "same") * 0.05
    env = np.minimum(1, t / 0.08) * np.minimum(1, np.maximum(0, (dur - t) / 0.25))
    return (s + breath) * env * 0.07


def pluck(f, dur=1.2):
    n = int(dur * SR)
    p = int(SR / f)
    buf = rng.uniform(-1, 1, p)
    out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.997
    return out * 0.06


def bass(f, dur=0.8):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 3) * np.minimum(1, t / 0.01) * 0.15


def pad(freqs, dur, att=1.5, rel=2.0):
    t = np.arange(int(dur * SR)) / SR
    s = sum(np.sin(2 * np.pi * f * 2 ** (d / 12) * t + rng.uniform(0, 6)) for f in freqs for d in (-0.08, 0.08))
    return s * np.minimum(1, t / att) * np.minimum(1, np.maximum(0, (dur - t) / rel)) * 0.016


def drum(low=True):
    t = np.arange(int(0.35 * SR)) / SR
    f = (95 if low else 210) * (1 + 0.5 * np.exp(-t * 30))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (9 if low else 18))
    s += rng.normal(0, 1, len(t)) * np.exp(-t * 60) * 0.15
    return s * 0.11


# D major pentatonic-ish village progression: D - G - A - D(Bm)  (96 bpm)
beat = 60 / 96
bar = 4 * beat
CH = [[50, 62, 66, 69], [43, 62, 67, 71], [45, 61, 64, 69], [47, 62, 66, 71]]
MEL = [[(74, 1), (76, 0.5), (78, 0.5), (81, 1.5), (78, 0.5)], [(79, 1), (78, 0.5), (76, 0.5), (74, 2)],
       [(76, 1), (78, 0.5), (76, 0.5), (73, 1), (69, 1)], [(71, 1), (74, 1), (76, 2)]]
k, t = 0, 0.0
while t < DUR:
    ch = CH[k % 4]
    add(pad([mtof(m) for m in ch[1:]], bar + 2.0), t)
    add(bass(mtof(ch[0])), t, gain=1.0)
    add(bass(mtof(ch[0] + 7)), t + 2 * beat, gain=0.6)
    for j, m in enumerate([ch[1], ch[2], ch[3], ch[2], ch[1] + 12, ch[3], ch[2], ch[3]]):
        add(pluck(mtof(m)), t + j * beat / 2 + rng.uniform(0, 0.012), pan=0.3 * (1 if j % 2 else -1), gain=0.8)
    for j in range(4):
        add(drum(j % 2 == 0), t + j * beat, pan=-0.1, gain=1.0 if j == 0 else 0.6)
        add(drum(False), t + j * beat + beat * 0.5, pan=0.2, gain=0.3)
    if t > 2.0 and k % 8 < 5:
        tt = t
        for m, d in MEL[k % 4]:
            add(flute(mtof(m), d * beat * 0.95), tt, pan=0.1, gain=0.8)
            tt += d * beat
    t += bar
    k += 1
st = D.SCENES[5][1] + 1.5
add(pad([mtof(m) for m in (62, 66, 69, 74, 78)], DUR - st, 3.0, 3.0) * 1.8, st)
out = np.c_[L, R] / np.max(np.abs(np.c_[L, R])) * 0.8
fade = np.minimum(1, np.arange(N) / SR) * np.minimum(1, (N - np.arange(N)) / (SR * 2.5))
out *= fade[:, None]


def wav(path, arr):
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(arr, -1, 1) * 32767).astype(np.int16).tobytes())


wav(f"{D.ROOT}/audio/music.wav", out)

# ------------------------------------------------------------------ SFX
SL, SR_ = np.zeros(N), np.zeros(N)
B = (SL, SR_)


def crackle(t0, t1, density=14, gain=1.0):
    n = int((t1 - t0) * SR)
    # low fire roar
    roar = np.convolve(rng.normal(0, 1, n), np.ones(200) / 200, "same") * 0.6
    env = np.minimum(1, np.arange(n) / (SR * 0.4)) * np.minimum(1, (n - np.arange(n)) / (SR * 0.4))
    add(roar * env * 0.25 * gain, t0, buf=B)
    for _ in range(int((t1 - t0) * density)):
        tt = rng.uniform(t0, t1 - 0.05)
        ln = int(rng.uniform(0.003, 0.02) * SR)
        c = rng.normal(0, 1, ln) * np.exp(-np.arange(ln) / (ln / 4))
        add(c * rng.uniform(0.1, 0.5) * gain, tt, pan=rng.uniform(-0.6, 0.6), buf=B)


def thud(t0, g=1.0):
    tt = np.arange(int(0.4 * SR)) / SR
    s = np.sin(2 * np.pi * 70 * tt) * np.exp(-tt * 14) + np.convolve(rng.normal(0, 1, len(tt)), np.ones(30) / 30, "same") * np.exp(-tt * 10) * 1.5
    add(s * 0.45 * g, t0, buf=B)


def water(t0, t1):
    n = int((t1 - t0) * SR)
    s = np.convolve(rng.normal(0, 1, n), np.ones(8) / 8, "same")
    mod = 0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 1.3 * np.arange(n) / SR)) ** 3
    env = np.minimum(1, np.arange(n) / (SR * 0.3)) * np.minimum(1, (n - np.arange(n)) / (SR * 0.5))
    add(s * mod * env * 0.12, t0, buf=B)
    for _ in range(int((t1 - t0) * 6)):
        tt = np.arange(int(0.08 * SR)) / SR
        f0 = rng.uniform(600, 1400)
        add(np.sin(2 * np.pi * f0 * (1 + 2 * tt) * tt) * np.exp(-tt * 40) * 0.08, rng.uniform(t0, t1 - 0.1),
            pan=rng.uniform(-0.5, 0.5), buf=B)


def peel(t0):
    """crisp fibrous tear: dense short clicks rising in a band, ~0.5 s"""
    ln = int(0.5 * SR)
    s = np.zeros(ln)
    for _ in range(140):
        i = int(rng.uniform(0, 0.45) * SR)
        cl = rng.normal(0, 1, 120) * np.exp(-np.arange(120) / 25)
        s[i:i + 120] += cl * rng.uniform(0.2, 1.0)
    s = np.diff(np.r_[0, s])  # brighten
    env = np.sin(np.pi * np.arange(ln) / ln) ** 0.5
    add(s * env * 0.35, t0, pan=0.1, buf=B)


for a, b, kind in D.SHOTS:
    if kind == "fire":
        crackle(a, b + 0.3, 12, 0.8)
    elif kind in ("macro1", "macro2"):
        crackle(a - 0.2, b + 0.3, 22, 1.2)
    elif kind == "dig":
        lt = 0.0
        while a + lt < b - 0.2:
            thud(a + lt + 0.4, 0.9)
            lt += 14 / 8 * 0.5 * 2  # one swing per anim loop
    elif kind == "wash":
        water(a, b)
    elif kind == "peel":
        for j in range(3):
            peel(a + 0.5 + j * 1.6)
    elif kind == "plate":
        crackle(a, b, 4, 0.35)
wav(f"{D.ROOT}/audio/sfx.wav", np.c_[SL, SR_] / max(1e-6, np.max(np.abs(np.c_[SL, SR_]))) * 0.7)
print("music + sfx written", DUR)
