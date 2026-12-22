"""Procedural devotional score: tanpura drone, soft pad, bansuri-like melody, festival percussion, temple bells."""
import os
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import timeline as TL  # noqa: E402

SR = 44100
T = TL.TOTAL
N = int(SR * T)
rs = np.random.RandomState(11)
SA = 146.83  # D3


def env(n, a, r):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    e[:na] = np.linspace(0, 1, na) if na else 1
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def add(buf, sig, t0, ch=None):
    i = int(t0 * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    if ch is None:
        buf[i:j] += sig[:j - i, None] if sig.ndim == 1 else sig[:j - i]
    else:
        buf[i:j, ch] += sig[:j - i]


def pluck(f, dur, bright=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.zeros(n)
    for h in range(1, 14):
        # jawari buzz: rich upper partials that decay slower
        a = (1 / h) * (0.6 + 0.4 * np.sin(h * 1.7)) * bright
        s += a * np.sin(2 * np.pi * f * h * t * (1 + 0.0004 * h)) * np.exp(-t * (0.9 + 0.12 * h))
    return s * env(n, 0.005, 0.3)


def bell(f, dur=5.0, amp=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.zeros(n)
    for r, a, d in ((1.0, 1.0, 0.9), (2.0, 0.5, 1.3), (2.76, 0.45, 1.8), (3.98, 0.3, 2.6), (5.4, 0.2, 3.4), (0.5, 0.35, 0.6)):
        s += a * np.sin(2 * np.pi * f * r * t + r) * np.exp(-t * d)
    s *= (1 + 0.15 * np.sin(2 * np.pi * 4.5 * t))
    return amp * s * env(n, 0.002, 0.5)


def flute(f, dur, amp=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * t) * np.clip(t / 0.4, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    s = np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
    breath = rs.normal(0, 1, n)
    breath = np.convolve(breath, np.ones(30) / 30, "same") * 0.12
    return amp * (s + breath) * env(n, 0.12, min(0.5, dur * 0.4))


def drum(kind):
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    if kind == "low":  # dhol bass
        f = 70 * (1 + 1.2 * np.exp(-t * 30))
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
    elif kind == "mid":  # mridangam-ish tone
        s = (np.sin(2 * np.pi * 280 * t) + 0.5 * np.sin(2 * np.pi * 560 * t)) * np.exp(-t * 14)
    else:  # slap / chik
        s = rs.normal(0, 1, n) * np.exp(-t * 45)
        s = np.convolve(s, [1, -0.9], "same")
    return s


out = np.zeros((N, 2))
S = TL.SCENES
VA = TL.VO_AT

# --- tanpura: Pa Sa' Sa' Sa cycle, panned, throughout
cyc = 2.2
t = 0.0
k = 0
pat = [1.5, 2.0, 2.0, 1.0]
while t < T - 1:
    f = SA * pat[k % 4]
    sig = pluck(f, 4.0, 0.9) * 0.05
    pan = 0.35 + 0.3 * (k % 4) / 3
    add(out, sig * (1 - pan), t, 0)
    add(out, sig * pan, t, 1)
    t += cyc / 4
    k += 1

# --- low pad (Sa + Pa) slow swell
tt = np.arange(N) / SR
pad = np.zeros(N)
for f, a in ((SA / 2, 0.6), (SA * 0.75, 0.35), (SA, 0.3), (SA * 1.5, 0.12)):
    pad += a * np.sin(2 * np.pi * f * tt + rs.uniform(0, 6)) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.07 * tt + f))
lvl = np.interp(tt, [0, 3, S[2], VA[2] + 12, VA[2] + 15, S[3], S[4], S[5], T - 4, T],
                [0, 0.5, 0.5, 0.9, 1.0, 0.6, 0.55, 0.7, 0.7, 0])
out += (pad * lvl * 0.05)[:, None]

# --- bansuri phrases (Sa Re ga Pa Dha Sa' : D Bhairav-ish flavour)
SW = {"S": 1.0, "r": 16 / 15, "g": 6 / 5, "m": 4 / 3, "P": 1.5, "d": 8 / 5, "S'": 2.0, "N": 15 / 8}
phr = [("P", 1.2), ("m", 0.6), ("g", 0.6), ("r", 0.9), ("S", 1.8)]
phr2 = [("S", 0.6), ("r", 0.6), ("g", 1.2), ("P", 0.6), ("d", 0.6), ("P", 1.8)]
phr3 = [("S'", 1.4), ("N", 0.6), ("d", 0.6), ("P", 1.2), ("g", 0.8), ("S", 2.0)]


def play(ph, t0, oct_=2.0, amp=0.05):
    t = t0
    for nt, d in ph:
        sig = flute(SA * oct_ * SW[nt], d + 0.25, amp)
        add(out, sig * 0.8, t, 0)
        add(out, sig, t + 0.012, 1)
        t += d
    return t


play(phr, VA[1] + 6.0)
play(phr2, VA[1] + 13.0)
play(phr3, VA[3] + 0.5, amp=0.06)
play(phr2, VA[3] + 8.5, amp=0.055)
play(phr, VA[5] + 1.0, amp=0.05)
play(phr3, VA[5] + 9.0, amp=0.055)

# --- S3: rising suspense drone + swell into the reveal
rev = VA[2] + 14.6
n = int(16 * SR)
t3 = np.arange(n) / SR
rise = np.sin(2 * np.pi * (SA / 2) * t3) * 0.5 + np.sin(2 * np.pi * (SA / 2 * 1.007) * t3) * 0.5
rise *= np.clip(t3 / 14, 0, 1) ** 2 * np.exp(-np.clip(t3 - 14.6, 0, None) * 1.5)
add(out, rise * 0.09, rev - 14.6)

# --- S5 festival percussion (dhol / mridangam groove), 4 bars per ~2.4 s
beat = 0.3
t = S[4] + 0.1
i = 0
grv = ["low", "chik", "mid", "chik", "low", "mid", "chik", "mid"]
while t < S[5] - 0.2:
    kd = grv[i % 8]
    a = {"low": 0.22, "mid": 0.12, "chik": 0.06}[kd]
    fade = min(1.0, (t - S[4]) / 1.5, (S[5] - t) / 1.0)
    add(out, drum(kd) * a * fade, t)
    t += beat
    i += 1

# --- temple bells at key moments
for tb, f, a in ((S[1] + 0.1, 880, 0.08), (rev, 660, 0.12), (VA[3] + 4.0, 990, 0.09), (S[5] + 0.1, 880, 0.08),
                 (TL.TOTAL - 4.0, 660, 0.12)):
    b = bell(f, 6.0, a)
    add(out, b * 0.9, tb, 0)
    add(out, b, tb + 0.01, 1)

# master fade
fade = np.interp(tt, [0, 1.0, T - 3, T], [0, 1, 1, 0])
out *= fade[:, None]
out /= max(1e-6, np.abs(out).max()) / 0.8

os.makedirs(TL.AUD, exist_ok=True)
with wave.open(f"{TL.AUD}/music.wav", "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("music", T)
