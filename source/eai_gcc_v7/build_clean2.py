import subprocess, numpy as np, sys
sys.path.insert(0, '.')
from demosaic import demosaic, frame_weight
W, H = 1920, 1080; FS = W * H * 3
r = np.load('blocky.npy')
w = np.array([frame_weight(x) for x in r])
# temporal smoothing of the strength: hold the max over +-4 frames, then average over 7 frames
wm = np.array([w[max(0, i - 4):i + 5].max() for i in range(len(w))])
ws = np.convolve(wm, np.ones(7) / 7, mode='same')
np.save('demosaic_weight.npy', ws)
pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', 'clean.mkv', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, bufsize=FS * 2)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                        '-c:v', 'libx264', '-preset', 'veryfast', '-qp', '0', '-pix_fmt', 'yuv444p', 'clean2.mkv'], stdin=subprocess.PIPE)
i = 0
while True:
    a = pr.stdout.read(FS)
    if len(a) < FS: break
    f = np.frombuffer(a, np.uint8).reshape(H, W, 3)
    o, _ = demosaic(f, float(ws[min(i, len(ws) - 1)]))
    enc.stdin.write(o.tobytes()); i += 1
enc.stdin.close(); enc.wait(); print('frames', i, 'affected', int((ws > 0.01).sum()))
