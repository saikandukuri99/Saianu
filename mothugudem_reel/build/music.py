"""Soft modern explainer bed (135 s) + a soft UI click, synthesised with numpy."""
import wave
import numpy as np
import explainer as E

SR = 44100
DUR = E.TOTAL
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(7)
BPM = 96
BEAT = 60 / BPM
BAR = BEAT * 4
STARTS = [s[1] for s in E.SCENES]
S2, S3, S4, S7 = STARTS[1], STARTS[2], STARTS[3], STARTS[6]


def mtof(m):
    return 440 * 2 ** ((m - 69) / 12)


PROG = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])]  # Am F C G
L = np.zeros(N)
R = np.zeros(N)


def seg_env(n, a=0.4, r=0.6):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    e[:na] = np.linspace(0, 1, na)
    e[-nr:] = np.minimum(e[-nr:], np.linspace(1, 0, nr))
    return e


# pads + bass: one chord per bar (2 bars per chord)
nbar = int(DUR / BAR) + 1
for b in range(nbar):
    t0 = b * BAR
    i0 = int(t0 * SR)
    n = min(int(BAR * SR * 1.15), N - i0)
    if n <= 0:
        break
    bass, ch = PROG[(b // 2) % 4]
    tt = np.arange(n) / SR
    env = seg_env(n, 0.5, 0.9)
    pad = np.zeros(n)
    for j, m in enumerate(ch + [ch[0] + 12]):
        f = mtof(m)
        for dc in (-4, 4):
            ff = f * 2 ** (dc / 1200)
            pad += (np.sin(2 * np.pi * ff * tt) + 0.3 * np.sin(4 * np.pi * ff * tt) + 0.12 * np.sin(6 * np.pi * ff * tt))
    pad *= 0.022 * env
    sub = (np.sin(2 * np.pi * mtof(bass - 12) * tt) * 0.16 + np.sin(2 * np.pi * mtof(bass) * tt) * 0.05) * env
    L[i0:i0 + n] += pad * 1.05 + sub
    R[i0:i0 + n] += pad * 0.95 + sub


def add(sig, at, gl=1.0, gr=1.0):
    i0 = int(at * SR)
    n = min(len(sig), N - i0)
    if n > 0:
        L[i0:i0 + n] += sig[:n] * gl
        R[i0:i0 + n] += sig[:n] * gr


def pluck(f, amp, dec=0.45):
    n = int(SR * 1.2)
    tt = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * k * tt) * 0.55 ** (k - 1) for k in range(1, 5))
    return s * np.exp(-tt / dec) * (1 - np.exp(-tt / 0.003)) * amp


def kick(amp):
    n = int(SR * 0.35)
    tt = np.arange(n) / SR
    f = 48 + 70 * np.exp(-tt / 0.03)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.12) * amp


def tick(amp):
    n = int(SR * 0.06)
    s = rng.normal(0, 1, n)
    s = np.diff(np.concatenate([[0], s]))
    return s * np.exp(-np.arange(n) / SR / 0.012) * amp


def level(x, pts):
    xs, ys = zip(*pts)
    return float(np.interp(x, xs, ys))


nbeat8 = int(DUR / (BEAT / 2))
for k in range(nbeat8):
    tb = k * BEAT / 2
    b = int(tb // BAR)
    bass, ch = PROG[(b // 2) % 4]
    arp_lvl = level(tb, [(0, 0.0), (S2 - 1, 0.0), (S2 + 0.5, 0.5), (S3, 0.6), (S4, 0.75), (STARTS[5], 0.9), (S7, 0.8), (S7 + 8, 0.5), (DUR, 0)])
    if arp_lvl > 0:
        notes = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 12, ch[2] + 12, ch[0] + 24, ch[2] + 12, ch[1] + 12]
        pan = 0.5 + 0.35 * np.sin(k * 0.7)
        add(pluck(mtof(notes[k % 8]), 0.05 * arp_lvl), tb, 2 * (1 - pan), 2 * pan)
    kl = level(tb, [(0, 0), (S3 - 0.5, 0), (S3 + 0.5, 0.6), (STARTS[4], 0.8), (S7, 0.9), (S7 + 6, 0.4), (DUR - 1.5, 0)])
    if kl > 0 and k % 2 == 0:
        add(kick(0.22 * kl), tb)
    hl = level(tb, [(0, 0), (S4 - 0.5, 0), (S4 + 0.5, 0.5), (S7, 0.7), (S7 + 6, 0.2), (DUR - 1.5, 0)])
    if hl > 0 and k % 2 == 1:
        add(tick(0.05 * hl), tb, 0.8, 1.2)

# hook: a gentle "switch on" bell at 1.1 s
for m, d in ((76, 0), (81, 0.08), (88, 0.16)):
    add(pluck(mtof(m), 0.08, 1.2), 1.05 - E.SHIFT + d)
# swells into each scene
for s in STARTS[1:]:
    n = int(SR * 1.2)
    nz = np.convolve(rng.normal(0, 1, n), np.ones(80) / 80, "same") * np.linspace(0, 1, n) ** 3 * 0.12
    add(nz, s - 1.2)
# final resolve chord
for m in (57, 64, 69, 72, 76):
    add(pluck(mtof(m), 0.06, 2.5), S7 + 7.2 + (m - 57) * 0.01)

master = np.array([level(x, [(0, 0.0), (0.5, 1.0), (DUR - 2.5, 1.0), (DUR, 0.0)]) for x in t[::441]])
master = np.repeat(master, 441)[:N]
L *= master
R *= master

# light reverb
ir_n = int(SR * 2.2)
tir = np.arange(ir_n) / SR
for ch_ in (0, 1):
    ir = rng.normal(0, 1, ir_n) * np.exp(-tir / 0.6)
    ir /= np.sqrt((ir ** 2).sum())
    x = L if ch_ == 0 else R
    nf = 1 << (len(x) + ir_n).bit_length()
    wet = np.fft.irfft(np.fft.rfft(x, nf) * np.fft.rfft(ir, nf), nf)[:len(x)]
    if ch_ == 0:
        L = x * 0.8 + wet * 0.35
    else:
        R = x * 0.8 + wet * 0.35
pk = max(abs(L).max(), abs(R).max())
out = (np.stack([L, R], 1) / pk * 0.85 * 32767).astype(np.int16)
with wave.open("/home/user/Saianu/mothugudem_reel/audio/music.wav", "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(out.tobytes())

# soft UI click
n = int(SR * 0.12)
tt = np.arange(n) / SR
c = (np.sin(2 * np.pi * 1800 * tt) * np.exp(-tt / 0.008) * 0.6 + np.sin(2 * np.pi * 900 * tt) * np.exp(-tt / 0.02) * 0.4)
c = (np.stack([c, c], 1) * 0.7 * 32767).astype(np.int16)
with wave.open("/home/user/Saianu/mothugudem_reel/audio/click.wav", "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(c.tobytes())
print("music.wav + click.wav written")
