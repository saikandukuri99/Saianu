import numpy as np, cv2, subprocess
W,H=1920,1080; S0=1860
G0=np.load('G_raw.npy')   # index i -> src 2330+i
ref=cv2.cvtColor(cv2.imread('rev/ref2600.png'),cv2.COLOR_BGR2GRAY)
s=0.5
def prep(g): return cv2.GaussianBlur(cv2.resize(g,None,fx=s,fy=s,interpolation=cv2.INTER_AREA),(0,0),1.0).astype(np.float32)
R=prep(ref)
mask=np.zeros(R.shape,np.uint8)
for (x0,y0,x1,y1) in [(97,452,1792,697),(97,735,1792,860),(97,880,1792,950)]:
    mask[int(y0*s):int(y1*s),int(x0*s):int(x1*s)]=255
p=subprocess.Popen(['ffmpeg','-v','error','-i','seg.mkv','-vf','trim=start_frame=470:end_frame=750','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE)
out=[]
for i in range(280):
    x=p.stdout.read(W*H)
    if len(x)<W*H: break
    f=np.frombuffer(x,np.uint8).reshape(H,W)
    src=2330+i
    g=G0[i].copy()
    sc=(g[0,0]+g[1,1])/2; w=np.array([[sc,0,g[0,2]*s],[0,sc,g[1,2]*s]],np.float32)
    try:
        cc,w=cv2.findTransformECC(R,prep(f),w,cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,200,1e-6),mask,1)
    except cv2.error: cc=-1
    out.append([src,cc,w[0,0],w[0,1],w[0,2]/s,w[1,0],w[1,1],w[1,2]/s])
    if i%20==0: print(src,'cc %.3f sx %.4f sy %.4f tx %.1f ty %.1f sh %.4f'%(cc,w[0,0],w[1,1],w[0,2]/s,w[1,2]/s,w[0,1]),flush=True)
np.save('G_ecc.npy',np.array(out))
