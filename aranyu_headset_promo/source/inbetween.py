"""Fill single missing frames of a slow shot by bidirectional optical flow (premultiplied RGBA)."""
import cv2,numpy as np,sys,os,shutil
from multiprocessing import Pool
cv2.setNumThreads(1)
def load(p): a=cv2.imread(p,-1).astype(np.float32); a[...,:3]*=a[...,3:]/255; return a
def mid(a,b):
    g=lambda q:cv2.cvtColor(np.clip((q[...,:3]+(255-q[...,3:])*.35)**.6*(255**.4),0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY)
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); A,B=g(a),g(b); f=d.calc(A,B,None); r=d.calc(B,A,None)
    h,w=A.shape; y,x=np.mgrid[0:h,0:w].astype(np.float32); m=lambda q,fl:cv2.remap(q,x-fl[...,0]*.5,y-fl[...,1]*.5,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return np.clip((m(a,f)+m(b,r))/2,0,255)
def save(p,q):
    q=q.copy(); al=np.maximum(q[...,3:],1e-3); q[...,:3]=np.clip(q[...,:3]*255/al,0,255); cv2.imwrite(p,np.rint(q).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,2])
def job(j):
    src,dst,s,i=j; n=lambda k:f'{src}/{s}_{k:04d}.png'; o=f'{dst}/{s}_{i:04d}.png'
    if os.path.exists(n(i)): shutil.copy(n(i),o)
    else: save(o,mid(load(n(i-1)),load(n(i+1))))
if __name__=='__main__':
    src,dst=sys.argv[1:3]
    if dst=='test':
        for s,i in(('s2',100),('s6',30),('s5',80),('s5',100)):
            n=lambda k:load(f'{src}/{s}_{k:04d}.png'); T=n(i); P=lambda q:round(float(10*np.log10(255**2/((q-T)**2).mean())),1); print(s,i,'interp PSNR',P(mid(n(i-1),n(i+1))),'| plain blend',P((n(i-1)+n(i+1))/2),'| hold',P(n(i-1)))
        sys.exit()
    os.makedirs(dst,exist_ok=True); D=dict(s1=120,s2=120,s3=60,s4=60,s5=120,s6=180)
    if len(sys.argv)>3: D={k:D[k] for k in sys.argv[3].split(',')}
    Pool(4).map(job,[(src,dst,s,i) for s,k in D.items() for i in range(k)])
