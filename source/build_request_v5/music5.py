# Procedural (royalty-free) score + SFX following the story mood.
# Act 1 (problem): D-minor drone, ticking clock, heartbeat, rising tension, stamp hit.
# Act 2 (solution): warm D-major pads, plucked arpeggio, light beat, sparkles.
import sys, math, wave
import numpy as np
from script5 import TL, TOTAL, ENDCARD, wt, wte

SR = 48000
N = int(TOTAL * SR) + SR
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(1)

def t_arr(n): return np.arange(n) / SR
def at(t): return int(t * SR)

def lowpass(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / np.sqrt(1 + (f / fc) ** 4), len(x))

def bandpass(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 / np.sqrt(1 + (f / hi) ** 4) * (1 - 1 / np.sqrt(1 + (f / lo) ** 4))
    return np.fft.irfft(X * g, len(x))

def add(sig, t0, gain=1.0, pan=0.0):
    i = at(t0)
    if i >= N: return
    sig = sig[: N - i]
    lg = math.cos((pan + 1) * math.pi / 4); rg = math.sin((pan + 1) * math.pi / 4)
    L[i:i + len(sig)] += sig * gain * lg * 1.414
    R[i:i + len(sig)] += sig * gain * rg * 1.414

def env(n, a=0.01, d=None, r=0.1):
    e = np.ones(n)
    na = max(1, int(a * SR)); nr = max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, na)
    e[-nr:] *= np.linspace(1, 0, nr)
    return e

def note(f, dur, kind="pad", amp=1.0):
    n = int(dur * SR); t = t_arr(n)
    if kind == "pad":
        s = sum((1 / k) * np.sin(2 * np.pi * f * k * t * (1 + 0.0015 * d)) for k in range(1, 7) for d in (-1, 1))
        s = s * env(n, 0.8, r=1.0) / 6
    elif kind == "pluck":
        s = sum((0.6 ** k) * np.sin(2 * np.pi * f * (k + 1) * t) for k in range(5)) * np.exp(-t * 6)
        s *= env(n, 0.003, r=0.05)
    elif kind == "bass":
        s = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * env(n, 0.01, r=0.15)
    elif kind == "bell":
        s = (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t) + 0.2 * np.sin(2 * np.pi * f * 5.4 * t)) * np.exp(-t * 3)
    return s * amp

def hz(m): return 440 * 2 ** ((m - 69) / 12)

S2 = TL[2]["start"]           # "Hey, take a breath" — the turn
END = TOTAL

# ---------------- Act 1: tension
n1 = at(S2 + 0.3)
t1 = t_arr(n1)
ramp = np.clip(t1 / S2, 0, 1)
drone = (np.sin(2 * np.pi * hz(38) * t1) * 0.5 + np.sin(2 * np.pi * hz(45) * t1) * 0.35 +
         np.sin(2 * np.pi * hz(50) * t1 + np.sin(t1 * 0.7) * 2) * 0.18 +
         np.sin(2 * np.pi * hz(51) * t1) * 0.08 * ramp)                # minor 2nd rub grows = unease
drone *= (0.55 + 0.45 * ramp) * np.minimum(1, t1 / 2.0)
wind = lowpass(rng.standard_normal(n1), 400) * 0.25 * (0.4 + 0.6 * ramp)
fade_out = np.ones(n1); k = at(0.6); fade_out[-k:] = np.linspace(1, 0, k)
add((drone + wind) * fade_out, 0, 0.22)
# ticking clock
tick = bandpass(rng.standard_normal(int(0.02 * SR)), 2500, 7000) * np.exp(-t_arr(int(0.02 * SR)) * 300)
tt = 0.8
i = 0
while tt < S2 - 0.2:
    add(tick, tt, 0.20 * (0.6 + 0.4 * tt / S2), pan=0.3 if i % 2 else -0.3)
    tt += 0.5; i += 1
# heartbeat (from line 2)
hb_n = int(0.25 * SR); th = t_arr(hb_n)
thump = np.sin(2 * np.pi * 52 * th * (1 - th * 0.8)) * np.exp(-th * 18)
tt = TL[1]["start"]
while tt < S2 - 0.4:
    add(thump, tt, 0.55); add(thump, tt + 0.22, 0.35)
    tt += 0.86
# stamp slam on "By Friday"
ts = wt(0, 20) + 0.05
bn = int(1.2 * SR); tb = t_arr(bn)
boom = np.sin(2 * np.pi * 45 * tb * (1 - tb * 0.3)) * np.exp(-tb * 5) + lowpass(rng.standard_normal(bn), 900) * np.exp(-tb * 14) * 0.8
add(boom, ts, 0.7)
# glitch zaps when towers flicker
for k in range(5):
    z = bandpass(rng.standard_normal(int(0.06 * SR)), 800, 4000) * 0.5
    add(z, wt(1, 13) + k * 0.35, 0.12, pan=(-0.6 if k % 2 else 0.6))
# riser into the turn
rn = at(2.2); tr = t_arr(rn)
riser = bandpass(rng.standard_normal(rn), 300, 6000) * (tr / tr[-1]) ** 2
add(riser, S2 - 2.2, 0.12)

# ---------------- Act 2: solution (D major, 96 bpm, 1 bar = 2.5 s)
BAR = 2.5
prog_ = [(50, [62, 66, 69]), (45, [61, 64, 69]), (47, [62, 66, 71]), (43, [62, 67, 71])]   # D A Bm G
# shimmer at the turn
for k, m in enumerate([74, 78, 81, 86]):
    add(note(hz(m), 3.0, "bell", 0.5), S2 + 0.05 + k * 0.12, 0.10, pan=-0.4 + k * 0.25)
t_pluck = TL[3]["start"] - 0.2
t_beat = TL[4]["start"] - 0.2
bar = 0
tb_ = S2 + 0.3
while tb_ < END - 1.0:
    root, chord = prog_[bar % 4]
    last = tb_ + BAR > ENDCARD + 0.2
    dur = BAR + (3.0 if last else 0.6)
    for m in chord:
        add(note(hz(m), dur, "pad"), tb_, 0.05, pan=(m % 3 - 1) * 0.3)
    add(note(hz(root - 12 + 12), BAR * 0.95, "bass"), tb_, 0.11 if tb_ > t_beat else 0.06)
    if tb_ >= t_pluck:
        arp = chord + [chord[0] + 12, chord[1] + 12, chord[2] + 12, chord[1] + 12, chord[0] + 12]
        for k in range(8):
            add(note(hz(arp[k % len(arp)] + 12), 0.5, "pluck"), tb_ + k * BAR / 8, 0.05, pan=0.5 if k % 2 else -0.5)
    if tb_ >= t_beat and not last:
        for b in range(4):
            kn = int(0.3 * SR); tk = t_arr(kn)
            kick = np.sin(2 * np.pi * 60 * tk * (1 + 2.5 * np.exp(-tk * 40))) * np.exp(-tk * 12)
            add(kick, tb_ + b * BAR / 4, 0.28)
            hn = int(0.05 * SR)
            hat = bandpass(rng.standard_normal(hn), 7000, 14000) * np.exp(-t_arr(hn) * 80)
            add(hat, tb_ + b * BAR / 4 + BAR / 8, 0.10, pan=0.4)
            if b % 2 == 1:
                cn = int(0.2 * SR)
                clap = bandpass(rng.standard_normal(cn), 1000, 5000) * np.exp(-t_arr(cn) * 25)
                add(clap, tb_ + b * BAR / 4, 0.09)
    if last:
        break
    tb_ += BAR; bar += 1
# final ring
add(note(hz(50), 5.0, "bass"), ENDCARD, 0.11)
add(note(hz(43), 5.0, "bass"), ENDCARD + 4.4, 0.09)
for m in [62, 66, 69, 74]:
    add(note(hz(m), 4.9, "pad"), ENDCARD, 0.055)
for m in [62, 67, 71, 74]:
    add(note(hz(m), 5.0, "pad"), ENDCARD + 4.4, 0.05)
for k, m in enumerate([86, 83, 79, 74]):
    add(note(hz(m), 2.5, "bell"), ENDCARD + 3.45 + k * 0.08, 0.05, pan=0.4 - k * 0.25)
for k, m in enumerate([74, 78, 81, 86]):
    add(note(hz(m), 3.0, "bell"), ENDCARD + 0.1 + k * 0.1, 0.08, pan=-0.4 + k * 0.25)

# ---------------- SFX
def whoosh(dur=0.7):
    n = int(dur * SR); t = t_arr(n)
    s = bandpass(rng.standard_normal(n), 300, 3000) * np.sin(np.pi * t / dur) ** 2
    return s
for i in range(3, len(TL)):
    add(whoosh(), TL[i]["start"] - 0.4, 0.09)
add(whoosh(0.9), ENDCARD - 0.45, 0.09)
add(whoosh(0.5), wt(4, 15) - 0.3, 0.07)
def sparkle(t0, n=10, g=0.06):
    for k in range(n):
        m = 84 + [0, 4, 7, 12, 16, 19][k % 6]
        add(note(hz(m), 1.2, "bell"), t0 + k * 0.05, g, pan=rng.uniform(-0.7, 0.7))
sparkle(wt(3, 16))                       # "for good"
sparkle(wt(8, 10), 14, 0.07)             # "AI-activated"
# ANSWERED stamp + ticks
add(boom * 0.6, wt(8, 1) + 0.05, 0.35)
add(note(hz(81), 1.5, "bell"), wt(8, 1) + 0.1, 0.12)
for tt_ in [wt(8, 0) + 0.05, wt(8, 0) + 0.32]:
    add(note(hz(88), 0.5, "bell"), tt_, 0.05)
# result cards / footer badges
for tt_ in [wt(7, 2), wt(7, 2) + 0.15, wt(7, 11), wt(7, 13)]:
    add(note(hz(88), 0.6, "bell"), tt_, 0.05)
# retire power-down
pn = int(0.5 * SR); tp = t_arr(pn)
add(np.sin(2 * np.pi * (300 - 220 * tp / 0.5) * tp) * np.exp(-tp * 5), wt(3, 12), 0.06)
# strikethrough swish on "anymore"
add(whoosh(0.35), wt(8, 8) - 0.05, 0.08)
def clicks(t0, dur, n, g=0.06):
    for k in range(n):
        cl = bandpass(rng.standard_normal(int(0.012 * SR)), 2000, 8000) * np.exp(-t_arr(int(0.012 * SR)) * 400)
        add(cl, t0 + dur * k / n + rng.uniform(-0.02, 0.02), g, pan=0.2)
clicks(wt(6, 4), TL[7]["start"] - 0.45 - wt(6, 4), 60)
clicks(wt(4, 6), 0.9, 19, 0.05)
add(note(hz(76), 0.3, "pluck"), wt(7, 0), 0.08)     # Ask button
for k in range(12):
    add(note(hz(96), 0.08, "pluck"), wt(2, 15) - 0.1 + k * 0.05, 0.03)
for k in range(12):
    add(note(hz(91), 0.08, "pluck"), wt(4, 18) - 0.1 + k * 0.05, 0.03)

sparkle(ENDCARD + 0.8, 14, 0.05)
sparkle(ENDCARD + 2.3, 8, 0.04)
mix = np.stack([L, R], 1)[: int(TOTAL * SR)]
# fade out end
fo = int(1.2 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
mix /= max(1e-6, np.abs(mix).max()) / 0.8
out = sys.argv[1] if len(sys.argv) > 1 else "music.wav"
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("wrote", out, mix.shape[0] / SR)
