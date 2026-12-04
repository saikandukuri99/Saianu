# VAD-guided music ducking without stems.
# Music spectrum is learned from the gaps between words (Silero speech prob low),
# then removed from speech frames with a smoothed Wiener mask; outside speech plain gain.
import numpy as np, subprocess, sys, torch, cv2
from silero_vad import load_silero_vad
IN, OUT, GDB = sys.argv[1], sys.argv[2], float(sys.argv[3])
g = 10 ** (GDB / 20)
SR = 48000
raw = subprocess.run(['ffmpeg','-v','error','-i',IN,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout
x = np.frombuffer(raw, np.float32).reshape(-1, 2).T.astype(np.float64)
N = x.shape[1]
# speech probability per 32 ms at 16k
m16 = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',IN,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout, np.float32)
model = load_silero_vad(onnx=True); model.reset_states()
probs = []
for i in range(0, len(m16) - 511, 512):
    probs.append(float(model(torch.from_numpy(m16[i:i+512].copy()), 16000)))
probs = np.array(probs); tp = (np.arange(len(probs)) * 512 + 256) / 16000
NF, H = 2048, 512
win = np.sqrt(np.hanning(NF + 1)[:NF])
pad = np.pad(x, ((0, 0), (NF, NF + H)))
nfr = (pad.shape[1] - NF) // H
idx = np.arange(NF)[None, :] + H * np.arange(nfr)[:, None]
X = np.stack([np.fft.rfft(pad[c][idx] * win, axis=1) for c in range(2)])  # (2, T, F)
P = (np.abs(X) ** 2).mean(0)
tf = (np.arange(nfr) * H + NF / 2 - NF) / SR
p = np.interp(tf, tp, probs)
gap = p < 0.2
# music PSD: mean over gap frames in a +-3 s window; fallback low percentile
T, F = P.shape
hw = int(3.0 * SR / H)
cs = np.cumsum(np.vstack([np.zeros((1, F)), P * gap[:, None]]), 0)
cn = np.cumsum(np.r_[0, gap.astype(float)])
lo = np.clip(np.arange(T) - hw, 0, T); hi = np.clip(np.arange(T) + hw + 1, 0, T)
cnt = cn[hi] - cn[lo]
Pm = (cs[hi] - cs[lo]) / np.maximum(cnt, 1)[:, None]
fb = np.percentile(P, 20, axis=0)[None, :]
Pm = np.where((cnt >= 8)[:, None], Pm, fb)
Pm = cv2.blur(Pm.astype(np.float32), (3, 1)).astype(np.float64)  # smooth over freq
Pv = np.maximum(P - 2.5 * Pm, 0)
Wv = Pv / (Pv + Pm + 1e-12)
Wv = cv2.GaussianBlur(Wv.astype(np.float32), (5, 3), 0).astype(np.float64)  # (freq, time) smoothing
# speech presence (smoothed) gates the mask; pure gaps get plain gain
sp = np.convolve(p > 0.35, np.ones(9) / 9, 'same')
Wv *= np.clip(sp * 1.5, 0, 1)[:, None]
G = Wv + g * (1 - Wv)
Y = X * G[None]
y = np.zeros((2, pad.shape[1]))
wsum = np.zeros(pad.shape[1])
for t in range(nfr):
    s = t * H
    y[:, s:s+NF] += np.fft.irfft(Y[:, t], n=NF, axis=1) * win
    wsum[s:s+NF] += win ** 2
y = y / np.maximum(wsum, 1e-8)
y = y[:, NF:NF + N]
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_f32le',OUT], input=y.T.astype(np.float32).tobytes(), check=True)
print('gap fraction %.2f' % gap.mean())
