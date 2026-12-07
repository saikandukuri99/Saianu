# Original corporate/tech underscore, synthesized in code. usage: music.py D2 TOTAL out.wav
import sys, numpy as np, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt
D2=float(sys.argv[1]); TOTAL=float(sys.argv[2]); OUT=sys.argv[3]; D3=float(sys.argv[4]) if len(sys.argv)>4 else 0.0
SR=48000; N=int(TOTAL*SR)+SR
BPM=112; B=60/BPM; BAR=4*B
D0=float(sys.argv[5]) if len(sys.argv)>5 else 0.0
def T(v3):  # v3 timeline -> final timeline
    x = v3 if v3<21.55 else (v3+D2 if v3<113.75 else v3+D2+D3)
    return x if x<18.6 else x-D0
rng=np.random.default_rng(3)
L=np.zeros(N); R=np.zeros(N)
def add(sig,t0,gain=1.0,pan=0.0):
    i=int(t0*SR);
    if i>=N: return
    s=sig[:N-i]*gain; L[i:i+len(s)]+=s*np.sqrt((1-pan)/2)*1.414; R[i:i+len(s)]+=s*np.sqrt((1+pan)/2)*1.414
mf=lambda m:440*2**((m-69)/12)
def lp(x,fc,order=2): return sosfilt(butter(order,fc/(SR/2),'low',output='sos'),x)
def hp(x,fc,order=2): return sosfilt(butter(order,fc/(SR/2),'high',output='sos'),x)
def bp(x,lo,hi): return sosfilt(butter(2,[lo/(SR/2),hi/(SR/2)],'band',output='sos'),x)
def saw(f,dur):
    t=np.arange(int(dur*SR))/SR; x=np.zeros_like(t)
    for k in range(1,14):
        if f*k>12000: break
        x+=np.sin(2*np.pi*f*k*t+rng.uniform(0,6.28))/k
    return x*0.6
# ---- energy map (final-time ranges) ----
def rngs(*pairs): return [(T(a),T(b)) for a,b in pairs]
END=T(116.62)
groove_soft = rngs((4.3,21.55))
groove_full = rngs((21.55,33.5),(36.8,112.0))
breakdown   = rngs((33.5,36.8),(112.0,116.62))
def inr(t,rs): return any(a<=t<b for a,b in rs)
# chord progression D minor: Dm Bb F C
CH=[[50,53,57],[46,50,53],[53,57,60],[48,52,55]]
start=0.0
nbars=int((END-start)/BAR)+2
# ---- pad ----
pad=np.zeros(N)
for b in range(int(TOTAL/BAR)+2):
    t0=b*BAR;
    if t0>TOTAL: break
    ch=CH[b%4] if t0<END else [50,57,62,65]
    dur=BAR*1.25 if t0<END else TOTAL-t0+0.5
    seg=np.zeros(int(dur*SR))
    for m in ch+[ch[0]+12]:
        for det in (-0.08,0,0.08):
            seg+=saw(mf(m)*2**(det/12),dur)
    n=len(seg); env=np.minimum(1,np.arange(n)/(0.35*SR))*np.minimum(1,(n-np.arange(n))/(0.5*SR))
    seg=lp(seg*env,1400 if t0<END else 1100)
    i=int(t0*SR); m=min(n,N-i); pad[i:i+m]+=seg[:m]
pad/=np.abs(pad).max()+1e-9
# intro swell
tt=np.arange(N)/SR
padgain=np.where(tt<4.3,0.15+0.55*(tt/4.3)**2,0.55)
padgain=np.where(tt>=END,0.8*np.clip(1-(tt-END-3)/max(1,TOTAL-END-3),0,1),padgain)
# ---- sidechain envelope from kicks ----
kicks=[]
t=4.3
while t<END:
    if inr(t,groove_full): kicks.append(t)
    elif inr(t,groove_soft) and int(round((t-4.3)/B))%2==0: kicks.append(t)
    t+=B
sc=np.ones(N)
for k in kicks:
    i=int(k*SR); n=int(0.35*SR); e=1-0.55*np.exp(-np.arange(n)/(0.09*SR)); m=min(n,N-i); sc[i:i+m]=np.minimum(sc[i:i+m],e[:m])
padsig=pad*padgain*sc
add(padsig,0,0.32,0)
# ---- kick ----
def kick():
    n=int(0.35*SR); t=np.arange(n)/SR; f=45+75*np.exp(-t/0.03); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-t/0.16)+0.3*np.exp(-t/0.004)*rng.uniform(-1,1,n)
K=kick()
for k in kicks: add(K,k,0.55)
# ---- hats / clap ----
def hat(d=0.045):
    n=int(0.12*SR); return hp(rng.uniform(-1,1,n),7000)*np.exp(-np.arange(n)/(d*SR))
def clap():
    n=int(0.3*SR); x=bp(rng.uniform(-1,1,n),900,3500); e=np.zeros(n)
    for o in (0,0.012,0.024): i=int(o*SR); e[i:]+=np.exp(-np.arange(n-i)/(0.05*SR))
    return x*e
H=hat(); Ho=hat(0.12); C=clap()
t=4.3; bi=0
while t<END:
    if inr(t,groove_full):
        add(H,t+B/2,0.12,0.3)
        if bi%4 in (1,3) and t>T(36.8): add(C,t,0.22,-0.1)
        if bi%2==1: add(hat(0.02),t+B*0.75,0.06,-0.3)
    t+=B; bi+=1
# ---- bass (8ths on root) ----
t=4.3;
while t<END:
    if inr(t,groove_full) or inr(t,groove_soft):
        b=int((t)/BAR); root=CH[b%4][0]-24
        n=int(B/2*SR*0.9); tt2=np.arange(n)/SR
        x=np.tanh(1.6*(np.sin(2*np.pi*mf(root)*tt2)+0.25*np.sin(4*np.pi*mf(root)*tt2)))*np.minimum(1,tt2/0.005)*np.exp(-tt2/0.22)
        for h in (0,B/2): add(x,t+h,0.30 if inr(t,groove_full) else 0.18)
    t+=B
# ---- pluck arpeggio 16ths with delay ----
arp=np.zeros(N)
t=4.3; s=0
while t<END:
    if not inr(t,breakdown) or True:
        b=int(t/BAR); ch=CH[b%4]; pat=[0,1,2,3,2,1,2,3]
        notes=[ch[0]+12,ch[1]+12,ch[2]+12,ch[0]+24]
        m=notes[pat[s%8]]; n=int(0.22*SR); tt2=np.arange(n)/SR
        x=(np.sin(2*np.pi*mf(m)*tt2)+0.35*np.sin(4*np.pi*mf(m)*tt2)+0.12*np.sin(6*np.pi*mf(m)*tt2))*np.exp(-tt2/0.07)
        g=0.10 if inr(t,groove_soft) else (0.07 if inr(t,breakdown) else 0.13)
        i=int(t*SR); mm=min(n,N-i); arp[i:i+mm]+=x[:mm]*g
    t+=B/4; s+=1
dl=int(B*0.75*SR); arpd=arp.copy()
for k in range(1,4): arpd[dl*k:]+=arp[:-dl*k]*(0.35**k)
add(arpd*sc,0,0.9,0.15)
# ---- risers + impacts ----
def riser(dur):
    n=int(dur*SR); t=np.arange(n)/SR; x=rng.uniform(-1,1,n)
    out=np.zeros(n); blk=2048
    for i in range(0,n,blk):
        fc=300+9000*(i/n)**2; out[i:i+blk]=bp(x[i:i+blk+256],fc*0.6,min(fc*1.4,20000))[:len(out[i:i+blk])]
    sw=np.sin(2*np.pi*np.cumsum(200+800*(t/dur)**2)/SR)*0.25
    return (out+sw)*(t/dur)**2
def impact():
    n=int(3.0*SR); t=np.arange(n)/SR; f=35+60*np.exp(-t/0.08)
    boom=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/0.9)
    tail=lp(rng.uniform(-1,1,n),2500)*np.exp(-t/0.7)*0.25
    return boom+tail
for a in (4.3, 36.8, 116.62):
    add(riser(3.0),T(a)-3.0,0.16)
    add(impact(),T(a),0.5)
add(riser(2.5),T(21.55)-2.5,0.08)
# ---- reverb on everything (light) ----
ir_n=int(1.6*SR); ir=rng.uniform(-1,1,ir_n)*np.exp(-np.arange(ir_n)/(0.45*SR)); ir=lp(ir,5000); ir/=np.sqrt((ir**2).sum())
Lw=fftconvolve(L,ir)[:N]; Rw=fftconvolve(R,ir[::-1].copy())[:N]
L2=L+0.18*Lw; R2=R+0.18*Rw
mix=np.stack([L2,R2],1)
mix=hp(mix.T,30).T
# fade in/out
fi=int(0.05*SR); mix[:fi]*=np.linspace(0,1,fi)[:,None]
tot=int(TOTAL*SR); mix=mix[:tot]; fo=int(2.5*SR); mix[-fo:]*=np.linspace(1,0,fo)[:,None]
mix/=np.abs(mix).max()+1e-9; mix*=0.89
sf.write(OUT,mix.astype(np.float32),SR,subtype='PCM_24'); print('ok',len(mix)/SR)
