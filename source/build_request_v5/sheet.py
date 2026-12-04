import sys, glob
from PIL import Image, ImageDraw
fs=sorted(glob.glob(sys.argv[2]+'/s_*.png'))
w,h=960,540; cols=3
rows=(len(fs)+cols-1)//cols
S=Image.new('RGB',(w*cols,h*rows))
for i,f in enumerate(fs):
    im=Image.open(f).resize((w,h)); S.paste(im,((i%cols)*w,(i//cols)*h))
    ImageDraw.Draw(S).text(((i%cols)*w+8,(i//cols)*h+8),f.split('/')[-1][2:-4],fill=(255,255,0))
S.save(sys.argv[1])
