import sys, time
sys.argv=[sys.argv[0]]+sys.argv[1:]
import render6 as R
from PIL import Image
ts=[float(x) for x in sys.argv[1].split(',')]
for t in ts:
    t0=time.time(); im=R.frame(t); dt=time.time()-t0
    im.resize((R.FW//2,R.FH//2),Image.LANCZOS).save(sys.argv[2]+'/s_%06.2f.png'%t); print(t, round(dt,2), flush=True)
