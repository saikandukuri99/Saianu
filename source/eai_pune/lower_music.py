"""Lower the background music in a finished VO+music mix, keeping the voice level.

- Outside voice lines (padded): plain gain = MUSIC_GAIN (the audio there is music only).
- Inside voice lines: per-bin soft mask. The music spectrum is estimated from the
  music-only frames within +-WIN seconds; bins dominated by music get MUSIC_GAIN,
  bins dominated by voice keep gain 1.
Usage: lower_music.py mix.wav vo_times.txt out.wav gain_db
"""
import sys, wave, numpy as np

src, times, out, gdb = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
MUSIC_GAIN = 10 ** (gdb / 20)
raw = np.fromfile(src, np.uint8)
# read float32 wav via ffmpeg-produced file: find 'data' chunk
b = raw.tobytes(); i = b.find(b'data'); n = int.from_bytes(b[i + 4:i + 8], 'little')
x = np.frombuffer(b[i + 8:i + 8 + n], np.float32).reshape(-1, 2).astype(np.float64)
SR = 48000

def tc(s):
    h, m, sec, f = map(int, s.split(':')); return h * 3600 + m * 60 + sec + f / 30
lines = [tuple(map(tc, l.split())) for l in open(times) if l.strip()]

NF, HOP = 2048, 512
win = np.hanning(NF)
nfr = 1 + (len(x) - NF) // HOP
pad = np.zeros((nfr * HOP + NF, 2)); pad[:len(x)] = x
idx = np.arange(NF)[None, :] + HOP * np.arange(nfr)[:, None]
tfr = (np.arange(nfr) * HOP + NF / 2) / SR

# voice activity from the script timings (padded for breaths and decays)
vad = np.zeros(nfr)
for s, e in lines:
    vad[(tfr > s - 0.10) & (tfr < e + 0.12)] = 1
# smooth the switch (60 ms) so gain changes are not audible clicks
k = int(0.06 * SR / HOP) * 2 + 1
vad_s = np.convolve(vad, np.ones(k) / k, mode='same')

y = np.zeros_like(pad)
norm = np.zeros(len(pad))
for ch in range(2):
    X = np.fft.rfft(pad[idx, ch] * win, axis=1)
    P = np.abs(X) ** 2
    G = np.ones_like(P)
    # music (background) spectrum under the voice: minimum statistics.
    # Smooth power over time, take the per-bin minimum over a 1.5 s window, correct the bias.
    Ps = P.copy()
    for j in range(1, nfr):
        Ps[j] = 0.8 * Ps[j - 1] + 0.2 * P[j]
    from numpy.lib.stride_tricks import sliding_window_view as sw
    Wm = int(1.5 * SR / HOP)
    Pp = np.pad(Ps, ((Wm // 2, Wm - Wm // 2 - 1), (0, 0)), mode='edge')
    Pm = np.empty_like(Ps)
    for c0 in range(0, Ps.shape[1], 128):
        Pm[:, c0:c0 + 128] = sw(Pp[:, c0:c0 + 128], Wm, axis=0).min(axis=-1)
    Pm *= 2.0
    vfrac = np.clip(1 - Pm / (P + 1e-12), 0, 1)   # share of each bin that is voice
    G = vfrac + (1 - vfrac) * MUSIC_GAIN
    # smooth the mask over time and frequency to avoid musical-noise artifacts
    Gp = np.pad(G, ((2, 2), (3, 3)), mode='edge')
    G = sw(Gp, (5, 7)).mean(axis=(2, 3))
    # blend with the plain gain outside voice
    G = vad_s[:, None] * G + (1 - vad_s[:, None]) * MUSIC_GAIN
    Y = np.fft.irfft(X * G, n=NF, axis=1) * win
    for j in range(nfr):
        y[j * HOP:j * HOP + NF, ch] += Y[j]
        if ch == 0: norm[j * HOP:j * HOP + NF] += win ** 2
y = y[:len(x)] / np.maximum(norm[:len(x)], 1e-8)[:, None]
pk = np.abs(y).max()
print('peak', 20 * np.log10(pk))
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR)
    i24 = np.clip(np.round(y * 8388607), -8388608, 8388607).astype(np.int32)
    w.writeframes(np.frombuffer(i24.astype('<i4').tobytes(), np.uint8).reshape(-1, 4)[:, :3].tobytes())
