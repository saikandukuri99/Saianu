"""Original brand BGM for ARANYU, fully synthesised (no samples, royalty free). 120 BPM, F minor, 22 s."""
import numpy as np, sys
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000; D=22.0; N=int(SR*D); rng=np.random.default_rng(7)
f=lambda m:440*2**((m-69)/12)
def flt(x,fc,k='low',o=2): return sosfilt(butter(o,np.array(fc)/(SR/2),k,output='sos'),x)
def put(b,x,t,g=1,pan=0):
    i=int(t*SR); n=min(len(x),N-i)
    if n<=0:return
    b[0,i:i+n]+=x[:n]*g*np.cos((pan+1)*np.pi/4)*1.414; b[1,i:i+n]+=x[:n]*g*np.sin((pan+1)*np.pi/4)*1.414
def T(d): return np.arange(int(d*SR))/SR
def saw(fr,d,ph=0): p=(fr*T(d)+ph)%1; return 2*p-1
def sweeplp(x,f0,f1,blk=1024,curve=1):
    out=np.zeros_like(x); zi=None
    for i in range(0,len(x),blk):
        fc=f0*(f1/f0)**((i/len(x))**curve); s=butter(2,min(fc,20000)/(SR/2),output='sos')
        if zi is None: zi=np.zeros((s.shape[0],2))
        out[i:i+blk],zi=sosfilt(s,x[i:i+blk],zi=zi)
    return out
pads=np.zeros((2,N));dr=np.zeros((2,N));bass=np.zeros((2,N));arp=np.zeros((2,N));fx=np.zeros((2,N))
CH=[[53,60,63,67,72],[49,56,60,65,68],[56,60,63,67,70],[51,58,62,65,70]]; RT=[29,25,32,27]
def pad(notes,d,fc0,fc1):
    L=[]
    for ch in(0,1):
        x=sum(saw(f(n)*(1+dt),d,rng.random()) for n in notes for dt in(-.006,-.0025,.0015,.005))
        x=sweeplp(x,fc0,fc1); e=np.minimum(1,T(d)/.25)*np.minimum(1,(d-T(d))/.35); L.append(x*e/len(notes)/2)
    return L
for b in range(11):
    t=b*2.0; c=CH[b%4] if b<10 else CH[0]
    fc=(180,420) if b==0 else (420,1500) if b==1 else (1500,2300) if b<6 else (500,900) if b==6 else (900,4200) if b==7 else (2600,3000)
    if b==10: fc=(2600,500)
    l,r=pad(c,2.3 if b<10 else 2.0,*fc); i=int(t*SR);n=min(len(l),N-i); g=.34 if b not in(8,9) else .42
    pads[0,i:i+n]+=l[:n]*g; pads[1,i:i+n]+=r[:n]*g
# sub drone intro
put(bass,np.sin(2*np.pi*f(29)*T(4))*np.minimum(1,T(4)/1.5),0,.22)
def kick():
    t=T(.42); ph=2*np.pi*np.cumsum(46+120*np.exp(-t*38))/SR; return np.tanh(np.sin(ph)*np.exp(-t*8)*1.6)+.18*flt(rng.normal(size=len(t)),3000,'high')*np.exp(-t*300)
def clap():
    t=T(.35); n=flt(rng.normal(size=len(t)),[900,6500],'band'); return n*(np.exp(-t*20)+.8*np.exp(-((t-.012)**2)*3e5)+.7*np.exp(-((t-.024)**2)*3e5))
def hat(d=.05): t=T(d*4); return flt(rng.normal(size=len(t)),8500,'high')*np.exp(-t/d)
K=kick();C=clap(); kt=[]
for i in range(44):
    t=i*.5
    if (4<=t<12) or (16<=t<20.1): put(dr,K,t,.62); kt.append(t)
    if (4<=t<12 or 16<=t<20) and i%2==1: put(dr,C,t,.17)
for i in range(176):
    t=i*.125; on=(4<=t<12) or (16<=t<20)
    if on: put(dr,hat(.022 if i%4!=2 else .06),t,(.05 if i%2 else .035)+(.05 if i%4==2 else 0),.25*(-1)**i)
    elif 1<=t<4 or 13<=t<16: put(dr,hat(.012),t,.022+.02*(i%4==0),.5*(-1)**i)
# bass pluck, syncopated
def bs(n,d):
    x=sweeplp(np.tanh(1.5*(saw(f(n+12),d)*.4+np.sin(2*np.pi*f(n)*T(d)*1)+.6*np.sin(2*np.pi*f(n+12)*T(d)))),900,140); return x*np.minimum(1,T(d)/.006)*np.minimum(1,(d-T(d))/.04)
for b in(2,3,4,5,8,9):
    for o,d in((.25,.22),(.5,.2),(.875,.3),(1.25,.22),(1.5,.2),(1.75,.22)): put(bass,bs(RT[b%4]+(12 if o==1.75 else 0),d),b*2+o,.34)
# glassy FM arp + lead
def bell(n,d=1.1,i=2.2): t=T(d); return np.sin(2*np.pi*f(n)*t+i*np.exp(-t*7)*np.sin(2*np.pi*f(n)*2.0*t))*np.exp(-t*4.2)
for b in range(1,10):
    c=CH[b%4]; seq=[c[1],c[3],c[4],c[2],c[4],c[3],c[1]+12,c[4]]
    for k in range(16):
        if b in(1,6) and k%2: continue
        put(arp,bell(seq[k%8]+12,.7,1.4),b*2+k*.125,(.045 if b in(1,6) else .06)*(1 if k%3==0 else .6),.6*np.sin(k*1.7))
for t,n in((16,84),(16.75,82),(17.5,79),(18,80),(18.75,79),(19.5,75),(20,77)): put(arp,bell(n,2.0,1.1),t,.15)
# fx: risers, impacts, whooshes
def riser(d): x=rng.normal(size=int(d*SR)); return sweeplp(x,300,12000)*(T(d)/d)**2.6
def impact():
    t=T(3); return np.tanh(1.8*np.sin(2*np.pi*np.cumsum(32+70*np.exp(-t*9))/SR)*np.exp(-t*2))*.8+flt(rng.normal(size=len(t)),2400)*np.exp(-t*4)*.5
def whoosh(d=.7): t=T(d); return flt(rng.normal(size=len(t)),[400,5000],'band')*np.exp(-((t-d*.6)/(d*.2))**2)
put(fx,riser(3.0),1.0,.22); put(fx,riser(3.4),12.6,.26)
for t,g in((4,.6),(16,.68),(20,.5)): put(fx,impact(),t,g)
for t in(8,10,12): put(fx,whoosh(),t-.42,.26,.3*(-1)**(t//2))
put(fx,whoosh(1.0),15.4,.35)
for k in range(8): put(fx,hat(.006),16.5+k*.0625,.10)   # price counter ticks
put(fx,bell(89,1.6,.8),17.0,.14)
# sidechain
sc=np.ones(N)
for t in kt:
    i=int(t*SR); n=min(int(.32*SR),N-i); sc[i:i+n]=np.minimum(sc[i:i+n],1-.72*(1-np.arange(n)/(.32*SR))**1.6)
pads*=sc;bass*=.25+.75*sc;arp*=.5+.5*sc
# silence dip right before the drops
gate=np.ones(N)
for t in(4,16): i=int((t-.13)*SR); gate[i:int(t*SR)]=np.linspace(1,.03,int(t*SR)-i)
pads*=gate;arp*=gate;fx*=gate
# reverb
rt=T(2.6); wet=np.zeros((2,N)); send=pads*.35+arp*.9+fx*.30+dr*.05
for ch in(0,1):
    ir=flt(flt(rng.normal(size=len(rt)),6500),220,'high')*np.exp(-rt*2.6); ir/=np.sqrt((ir**2).sum()); wet[ch]=fftconvolve(send[ch],ir)[:N]
mix=np.array([flt(pads[c],150,'high') for c in(0,1)])+dr+bass+arp+fx+wet*.55
mix=np.array([flt(mix[c],28,'high') for c in(0,1)]); mix/=np.percentile(np.abs(mix),99.7); mix=np.tanh(mix*.95)
fade=np.ones(N); k=int(1.1*SR); fade[-k:]=np.cos(np.linspace(0,np.pi/2,k)); fade[:2400]=np.linspace(0,1,2400); mix*=fade
mix*=.89/np.abs(mix).max(); wavfile.write(sys.argv[1],SR,(mix.T*32767).astype(np.int16))
