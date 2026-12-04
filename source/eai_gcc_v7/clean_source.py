"""Clean compression artifacts from the source film before compositing.
mild  = pp7 de-ringing (qp 8) + gentle adaptive temporal denoise: used on every frame.
strong = pp7 qp 22 + same temporal denoise: blended in on frames whose measured 8x8 blockiness
         is high (the dissolves between scenes), weight ramps from ratio 1.2 to 1.5.
Usage: clean.py REF BLOCKY_NPY OUT
"""
import sys, subprocess, numpy as np
REF, BN, OUT = sys.argv[1:4]
W, H = 1920, 1080; FS = W * H * 3 // 2
TD = 'atadenoise=s=7:0a=0.03:0b=0.07:1a=0.03:1b=0.07:2a=0.03:2b=0.07'
def rd(vf):
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-i', REF, '-an', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'],
                            stdout=subprocess.PIPE, bufsize=FS * 2)
r = np.load(BN)
pm, ps = rd(f'pp7=qp=8:mode=medium,{TD}'), rd(f'pp7=qp=22:mode=medium,{TD}')
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', f'{W}x{H}', '-r', '30',
                        '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-qp', '0', OUT], stdin=subprocess.PIPE)
i = 0
while True:
    a = pm.stdout.read(FS); b = ps.stdout.read(FS)
    if len(a) < FS: break
    w = float(np.clip((r[min(i, len(r) - 1)] - 1.2) / 0.3, 0, 1))
    if w > 0:
        A = np.frombuffer(a, np.uint8).astype(np.float32); B = np.frombuffer(b, np.uint8).astype(np.float32)
        a = np.clip(A * (1 - w) + B * w + 0.5, 0, 255).astype(np.uint8).tobytes()
    enc.stdin.write(a); i += 1
enc.stdin.close(); enc.wait(); print('frames', i)
