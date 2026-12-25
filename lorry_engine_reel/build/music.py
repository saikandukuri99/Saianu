"""Tech-documentary score (pulsing synth bass, pads, arpeggio blips) + procedural engine SFX bed (sfx_engine.wav):
diesel rumble with firing pulses, turbo whine (scene 2), injector hiss (scene 3), combustion thump (scene 4)."""
import wave
import numpy as np
import engine as D

SR = 48000
DUR = D.TOTAL + 0.5
N = int(SR * DUR)
rng = np.random.default_rng(7)


def mtof(m):
    return 440 * 2 ** ((m - 69) / 12)


class Bus:
    def __init__(self):
        self.L = np.zeros(N)
        self.R = np.zeros(N)

    def add(self, sig, t0, pan=0.0, gain=1.0):
        i = int(t0 * SR)
        if i >= N or i < 0:
            return
        sig = sig[:N - i] * gain
        self.L[i:i + len(sig)] += sig * (1 - pan)
        self.R[i:i + len(sig)] += sig * (1 + pan)


def saw(f, t):
    return 2 * ((f * t) % 1) - 1


def lp(x, a):
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += a * (x[i] - acc)
        y[i] = acc
    return y


def bassnote(f, dur):
    t = np.arange(int(dur * SR)) / SR
    s = saw(f, t) * 0.6 + np.sin(2 * np.pi * f * t)
    s = np.convolve(s, np.ones(24) / 24, "same")
    return s * np.exp(-t * 5) * np.minimum(1, t / 0.005) * 0.12


def blip(f, dur=0.35):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 14) * 0.05


def pad(freqs, dur, att=2.0, rel=2.5):
    t = np.arange(int(dur * SR)) / SR
    s = sum(np.sin(2 * np.pi * f * 2 ** (d / 12) * t + rng.uniform(0, 6)) for f in freqs for d in (-0.08, 0.08))
    return s * np.minimum(1, t / att) * np.minimum(1, np.maximum(0, (dur - t) / rel)) * 0.016


mus = Bus()
# Dm - Bb - F - C , 110 bpm, 2 bars per chord
beat = 60 / 110
CH = [[38, 62, 65, 69], [34, 58, 62, 65], [41, 60, 65, 69], [36, 60, 64, 67]]
k, t = 0, 0.0
while t < DUR:
    ch = CH[k % 4]
    dur = 8 * beat
    mus.add(pad([mtof(m) for m in ch[1:]], dur + 2.0), t)
    for j in range(16):
        mus.add(bassnote(mtof(ch[0] + (12 if j % 4 == 3 else 0)), beat / 2), t + j * beat / 2, gain=1.0 if j % 2 == 0 else 0.6)
    if t > 4:
        arp = [ch[1] + 12, ch[2] + 12, ch[3] + 12, ch[2] + 24]
        for j in range(16):
            if j % 3 != 2:
                mus.add(blip(mtof(arp[j % 4])), t + j * beat / 2, pan=0.5 * np.sin(j), gain=0.8)
    t += dur
    k += 1
st = D.SCENES[5][1] + 3.0
mus.add(pad([mtof(m) for m in (50, 57, 62, 65, 69, 74)], DUR - st, 3.0, 3.0) * 1.6, st)

sfx = Bus()
tt = np.arange(N) / SR
# diesel rumble: firing pulses (~28 Hz) through a low-pass, plus sub
fire = 28 + 3 * np.sin(2 * np.pi * 0.05 * tt)
ph = np.cumsum(fire) / SR
puls = np.maximum(0, np.sin(2 * np.pi * ph)) ** 6
noise = rng.normal(0, 1, N)
rumble = lp(noise * puls, 0.02) * 6 + np.sin(2 * np.pi * ph * 0.5) * 0.15 * puls
env = np.full(N, 0.35)
s1a, s1b = 0, D.SCENES[0][1] + D.wt(0, "కాస్ట్", 6) - 1.6
env[: int(s1b * SR)] = 0.8  # louder while the lorry climbs
rumble *= env
sfx.add(rumble * 0.5, 0)
# turbo whine during scene 2
a, b = D.SCENES[1][1], D.SCENES[1][2]
t2 = np.arange(int((b - a) * SR)) / SR
f = 2600 + 500 * np.minimum(1, t2 / 3)
whine = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.03 * np.minimum(1, t2 / 1.5) * np.minimum(1, (b - a - t2) / 1.0)
whine += lp(rng.normal(0, 1, len(t2)), 0.3) * 0.05 * np.minimum(1, t2 / 1.5) * np.minimum(1, (b - a - t2) / 1.0)
sfx.add(whine, a, pan=0.2)
# injector hiss (scene 3)
ti = D.SCENES[2][1] + D.wt(2, "ఇంజెక్టర్", 12) - 0.3
th = np.arange(int(1.6 * SR)) / SR
hiss = (rng.normal(0, 1, len(th)) - lp(rng.normal(0, 1, len(th)), 0.2)) * np.exp(-th * 2.5) * np.minimum(1, th / 0.05) * 0.18
sfx.add(hiss, ti)
# combustion thump (scene 4)
tb = D.SCENES[3][1] + D.wt(3, "మండి", 2.6)
tk = np.arange(int(1.5 * SR)) / SR
boom = (np.sin(2 * np.pi * (45 + 60 * np.exp(-tk * 8)) * tk) * 0.9 + lp(rng.normal(0, 1, len(tk)), 0.05) * 3) * np.exp(-tk * 3.5)
sfx.add(boom * 0.6, tb)


def wav(path, L, R, peak=0.8):
    out = np.c_[L, R]
    out = out / max(1e-9, np.max(np.abs(out))) * peak
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())


fade = np.minimum(1, np.arange(N) / (SR * 1.0)) * np.minimum(1, (N - np.arange(N)) / (SR * 2.5))
wav(f"{D.ROOT}/audio/music.wav", mus.L * fade, mus.R * fade)
wav(f"{D.ROOT}/audio/sfx_engine.wav", sfx.L * fade, sfx.R * fade)
print("music + sfx written", DUR)
