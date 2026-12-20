"""Warm documentary score for the santha reel: pads, piano arpeggios and a light shaker pulse in the market scenes."""
import wave
import numpy as np
import santha as D

SR = 48000
DUR = D.TOTAL + 0.5
N = int(SR * DUR)
L = np.zeros(N)
R = np.zeros(N)
rng = np.random.default_rng(3)


def mtof(m):
    return 440 * 2 ** ((m - 69) / 12)


def add(sig, t0, pan=0.0, gain=1.0):
    i = int(t0 * SR)
    if i >= N:
        return
    sig = sig[:N - i] * gain
    L[i:i + len(sig)] += sig * (1 - pan) * 0.5 ** 0.5 * 1.2
    R[i:i + len(sig)] += sig * (1 + pan) * 0.5 ** 0.5 * 1.2


def pad(freqs, dur, att=2.5, rel=3.0):
    t = np.arange(int(dur * SR)) / SR
    s = np.zeros_like(t)
    for f in freqs:
        for det in (-0.12, 0.0, 0.13):
            ff = f * 2 ** (det / 12)
            ph = rng.uniform(0, 2 * np.pi)
            s += np.sin(2 * np.pi * ff * t + ph + 0.4 * np.sin(2 * np.pi * 0.3 * t)) * 0.6
            s += 0.25 * np.sin(4 * np.pi * ff * t + ph)
    env = np.minimum(1, t / att) * np.minimum(1, np.maximum(0, (dur - t) / rel))
    return s * env * 0.02 * (1 + 0.15 * np.sin(2 * np.pi * 0.11 * t))


def piano(f, dur=2.6):
    t = np.arange(int(dur * SR)) / SR
    s = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (1.6 + k * 1.1)) / k ** 1.3 for k in range(1, 6))
    return s * np.minimum(1, t / 0.004) * 0.11


# G - D/F# - Em - C (each chord 4 s)
CH = [[43, 55, 59, 62], [42, 54, 57, 62], [40, 52, 55, 59], [36, 52, 55, 60]]
bar = 4.0
k = 0
t = 0.0
while t < DUR:
    ch = CH[k % 4]
    add(pad([mtof(m) for m in ch[1:]], bar + 3), t, pan=0.0)
    add(pad([mtof(ch[0] - 12)], bar + 3, 1.5, 2.5) * 1.4, t)
    if t > 3.5:  # gentle arpeggios after the hook opens
        notes = [ch[1] + 12, ch[2] + 12, ch[3] + 12, ch[2] + 24]
        for j in range(8):
            add(piano(mtof(notes[[0, 1, 2, 3, 2, 1, 2, 3][j]])), t + j * 0.5 + rng.uniform(0, 0.015),
                pan=0.4 * np.sin(j), gain=0.55 if j % 2 else 0.8)
    t += bar
    k += 1
# light shaker pulse while the market is busy (scene 2 .. end of scene 4)
def shaker(dur=0.09):
    t = np.arange(int(dur * SR)) / SR
    return rng.normal(0, 1, len(t)) * np.exp(-t * 45) * 0.025
t0, t1 = D.SCENES[2][1] + 1.0, D.SCENES[5][1] - 0.5
tt = t0
j = 0
while tt < t1:
    env = min(1, (tt - t0) / 3, (t1 - tt) / 3)
    add(np.convolve(shaker(), np.ones(8) / 8, "same"), tt, pan=0.3 if j % 2 else -0.3, gain=(1.0 if j % 2 == 0 else 0.55) * env)
    tt += 0.25
    j += 1
# final warm swell for the golden-hour close
st = D.SCENES[6][1] + D.V(4.6)
add(pad([mtof(m) for m in (55, 59, 62, 67, 71)], DUR - st, 3.0, 2.5) * 1.6, st)
mx = np.max(np.abs(np.c_[L, R]))
out = np.c_[L, R] / mx * 0.8
fade = np.minimum(1, np.arange(N) / (SR * 1.5)) * np.minimum(1, (N - np.arange(N)) / (SR * 2.0))
out *= fade[:, None]
with wave.open(f"{D.ROOT}/audio/music.wav", "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("music written", DUR)
