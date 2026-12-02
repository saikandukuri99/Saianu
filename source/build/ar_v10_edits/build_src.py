import subprocess, sys, numpy as np, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import titlecard
from scene3 import Scene3Edits
src, out, N = sys.argv[1], sys.argv[2], int(sys.argv[3])
FS = 1920 * 1080 * 3
ref = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{1200/30:.6f}', '-i', src, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
ed = Scene3Edits(np.frombuffer(ref, np.uint8).reshape(1080, 1920, 3))
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-frames:v', str(N), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=FS * 2)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '30', '-i', '-',
                        '-c:v', 'ffv1', '-level', '3', '-g', '1', '-pix_fmt', 'bgr0', out], stdin=subprocess.PIPE)
changed = 0
for f in range(N):
    b = dec.stdout.read(FS)
    if len(b) < FS: break
    if f <= titlecard.LAST or ed_range[0] <= f <= ed_range[1] if (ed_range := (798, 1328)) else False:
        img = np.frombuffer(b, np.uint8).reshape(1080, 1920, 3).astype(np.float32)
        if f <= titlecard.LAST:
            img = titlecard.process(f, img)
        img = ed.apply(f, img)
        b = np.clip(img + 0.5, 0, 255).astype(np.uint8).tobytes()
        changed += 1
    enc.stdin.write(b)
enc.stdin.close(); enc.wait(); dec.kill()
print('frames written', f + 1, 'edited', changed)
