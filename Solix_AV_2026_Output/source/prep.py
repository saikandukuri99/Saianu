from PIL import Image
import numpy as np, os
S='/tmp/claude-0/s/963260861154/scratchpad'; A=S+'/assets'; O=S+'/build/img'; os.makedirs(O,exist_ok=True)
# keyed solix logo (dark bg)
im=np.asarray(Image.open(A+'/v1_2.png').convert('RGB')).astype(float)/255
c=im[405:670,375:1545]
mx=c.max(axis=2)
a=np.clip((mx-0.22)/0.5,0,1)
col=np.where(a[...,None]>0.01, np.clip(c/np.maximum(a[...,None],1e-3),0,1),0)
# snap colours: red-ish -> brand red, else white
red=(col[...,0]>0.6)&(col[...,1]<0.45)
out=np.ones(c.shape); out[red]=[0.86,0.07,0.15]
Image.fromarray((np.dstack([out,a])*255).astype(np.uint8),'RGBA').save(O+'/solix_logo.png')
# customer tiles
g=Image.open(A+'/v2_82.png').convert('RGB')
k=0
for r in range(6):
  for cc in range(12):
    x=115+cc*142; y=330+r*86
    g.crop((x+7,y+6,x+128-7,y+70-6)).save(f'{O}/cust_{k:02d}.png'); k+=1
# analysts
g=Image.open(A+'/v2_91.png').convert('RGB')
for i in range(4):
  x=147+i*415; g.crop((x+16,482,x+386-16,708)).save(f'{O}/analyst_{i}.png')
# end card bands
g=Image.open(A+'/v2_99.png').convert('RGB')
bands={'end_logo':(380,140,1540,310),'end_title':(290,350,1630,422),'end_sub':(420,428,1500,478),'end_tag':(460,500,1460,565),'end_pills':(480,592,1440,690),'end_lock':(660,720,1260,880),'end_url':(760,905,1160,960)}
for n,b in bands.items(): g.crop(b).save(f'{O}/{n}.png')
print('ok', k)
