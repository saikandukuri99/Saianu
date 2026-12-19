"""Synthesise a soft, deep cinematic history score (72 s, stereo, 48 kHz)."""
import numpy as np
import wave

SR = 48000
DUR = 125.8
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(5)


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


CHORDS = [
    (0, 10.4, 38, [50, 53, 57]), (10.4, 17.5, 38, [50, 53, 57, 62]), (17.5, 24.6, 46, [50, 53, 58]),
    (24.6, 30.3, 43, [50, 55, 58]), (30.3, 36.0, 45, [49, 52, 57]), (36.0, 42.4, 38, [50, 53, 57]),
    (42.4, 48.8, 43, [50, 55, 58]), (48.8, 54.3, 46, [50, 53, 58]), (54.3, 59.8, 45, [49, 52, 57]),
    (59.8, 64.2, 38, [50, 53, 57, 62]), (64.2, 68.6, 46, [50, 53, 58, 62]), (68.6, 73.0, 43, [50, 55, 58, 62]),
    (73.0, 77.4, 45, [49, 52, 57, 61]), (77.4, 81.4, 46, [50, 53, 58, 62]), (81.4, 85.4, 41, [48, 53, 57, 60]),
    (85.4, 92.5, 48, [52, 55, 60, 64]), (92.5, 99.6, 41, [53, 57, 60, 65]), (99.6, 105.0, 46, [50, 53, 58, 62]),
    (105.0, 110.2, 48, [52, 55, 60, 64]), (110.2, 118.0, 41, [53, 57, 60, 65]), (118.0, 122.2, 48, [55, 60, 64, 67]),
    (122.2, 125.8, 41, [53, 57, 60, 67]),
]


def env_window(st, en, fade=1.6):
    e = np.clip((t - (st - fade / 2)) / fade, 0, 1)
    e2 = np.clip(((en + fade / 2) - t) / fade, 0, 1)
    w = np.minimum(e, e2)
    return 0.5 - 0.5 * np.cos(np.pi * w)


def pad_voice(freq, detune_c=5, harmonics=7, phase_seed=0):
    r = np.random.default_rng(phase_seed)
    outL = np.zeros(N)
    outR = np.zeros(N)
    for dc, pan in ((-detune_c, 0.75), (0, 0.5), (detune_c, 0.25)):
        f = freq * 2 ** (dc / 1200)
        sig = np.zeros(N)
        for k in range(1, harmonics + 1):
            sig += np.sin(2 * np.pi * f * k * t + r.uniform(0, 6.28)) / k ** 1.6
        outL += sig * pan
        outR += sig * (1 - pan)
    return outL, outR


L = np.zeros(N)
R = np.zeros(N)
for i, (st, en, bass, voices) in enumerate(CHORDS):
    w = env_window(st, en)
    idx = np.where(w > 0)[0]
    if len(idx) == 0:
        continue
    for j, m in enumerate(voices):
        vl, vr = pad_voice(mtof(m), phase_seed=i * 10 + j)
        lfo = 0.8 + 0.2 * np.sin(2 * np.pi * (0.07 + 0.02 * j) * t + j)
        L += vl * w * lfo * 0.10
        R += vr * w * lfo * 0.10
    # bass & sub drone
    sub = np.sin(2 * np.pi * mtof(bass - 12) * t) * 0.32 + np.sin(2 * np.pi * mtof(bass) * t) * 0.12
    L += sub * w
    R += sub * w

# dynamics curve: quiet hook, darker middle, lift in Scene 4/5
lvl = np.interp(t, [0, 3, 10.4, 59.8, 70, 77.4, 85.4, 110.2, 121, 124.6, 125.8], [0.0, 0.55, 0.6, 0.6, 0.8, 0.7, 0.8, 0.9, 0.95, 0.9, 0.0])

# low string tremolo in Scenes 2-3 for historical tension
trem_env = env_window(11.5, 76.5, 3.0)
for m in (38, 45):
    f = mtof(m)
    s = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.3 for k in range(1, 6))
    s *= 0.55 + 0.45 * np.sin(2 * np.pi * 7.0 * t) ** 2
    L += s * trem_env * 0.045
    R += s * trem_env * 0.045


# gentle plucked arpeggio (piano-like) after the match cut and in the finale
def pluck(freq, start, amp=0.12, decay=1.8):
    i0 = int(start * SR)
    n = int(SR * 3.5)
    if i0 >= N:
        return
    n = min(n, N - i0)
    tt = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * freq * k * tt) * (0.6 ** (k - 1)) for k in range(1, 6))
    s *= np.exp(-tt / decay) * (1 - np.exp(-tt / 0.004))
    L[i0:i0 + n] += s * amp * 0.9
    R[i0:i0 + n] += s * amp * 1.1


arp_sets = [(81.4, 85.3, [65, 69, 72, 76]), (85.4, 92.4, [64, 67, 72, 76]), (92.5, 99.5, [65, 69, 72, 77]), (99.6, 104.9, [65, 70, 74, 77]), (105.0, 110.1, [64, 67, 72, 76]), (110.2, 117.9, [65, 69, 72, 77]), (118.0, 122.1, [67, 72, 76, 79])]
step = 0.75
for st, en, notes in arp_sets:
    k = 0
    tt = st
    chord_end = min(en, next((c[1] for c in CHORDS if c[0] <= st < c[1]), en))
    while tt < chord_end - 0.2:
        pluck(mtof(notes[k % len(notes)]), tt, 0.07 if st < 85 else 0.09)
        k += 1
        tt += step
for m in (53, 57, 60, 65, 69):
    pluck(mtof(m), 122.25 + (m - 53) * 0.02, 0.09, 3.0)

# low tribal drum pulse through the 1922 scene
def drum(at, amp):
    i0 = int(at * SR)
    n = min(int(SR * 0.9), N - i0)
    tt = np.arange(n) / SR
    f = 70 + 60 * np.exp(-tt / 0.05)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.22) * amp
    L[i0:i0 + n] += x
    R[i0:i0 + n] += x


k = 0
tt = 61.0
while tt < 76.8:
    drum(tt, (0.20 if k % 4 == 0 else 0.11) * min(1, (tt - 60.5) / 4))
    tt += 0.62 if k % 2 == 0 else 0.48
    k += 1

L *= lvl
R *= lvl


# transition booms + reverse-noise swells
def boom(at, amp=0.55):
    i0 = int(at * SR)
    n = min(int(SR * 2.5), N - i0)
    tt = np.arange(n) / SR
    f = 34 + 26 * np.exp(-tt / 0.25)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-tt / 0.9) * amp
    L[i0:i0 + n] += s
    R[i0:i0 + n] += s
    # swell before
    m = int(SR * 1.2)
    j0 = max(0, i0 - m)
    nz = rng.normal(0, 1, i0 - j0)
    nz = np.convolve(nz, np.ones(60) / 60, mode="same")
    ramp = np.linspace(0, 1, i0 - j0) ** 3
    L[j0:i0] += nz * ramp * 0.25
    R[j0:i0] += nz * ramp * 0.25


for b, amp in ((10.4, 0.35), (24.6, 0.45), (36.0, 0.5), (48.8, 0.4), (59.8, 0.6), (77.4, 0.45), (85.4, 0.4), (99.6, 0.35), (110.2, 0.45)):
    boom(b, amp)

# simple stereo reverb via FFT convolution
ir_len = int(SR * 3.2)
tir = np.arange(ir_len) / SR
irL = rng.normal(0, 1, ir_len) * np.exp(-tir / 0.9)
irR = rng.normal(0, 1, ir_len) * np.exp(-tir / 0.9)
irL /= np.sqrt((irL ** 2).sum())
irR /= np.sqrt((irR ** 2).sum())


def conv(x, h):
    n = len(x) + len(h)
    nf = 1 << (n - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, nf) * np.fft.rfft(h, nf), nf)[:len(x)]
    return y


wetL, wetR = conv(L, irL), conv(R, irR)
L = L * 0.7 + wetL * 0.45
R = R * 0.7 + wetR * 0.45
peak = max(np.abs(L).max(), np.abs(R).max())
L, R = L / peak * 0.85, R / peak * 0.85
st = (np.stack([L, R], 1) * 32767).astype(np.int16)
with wave.open("/home/user/Saianu/maredumilli_reel/v2/audio/music2.wav", "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    wf.writeframes(st.tobytes())
print("music2.wav written")
