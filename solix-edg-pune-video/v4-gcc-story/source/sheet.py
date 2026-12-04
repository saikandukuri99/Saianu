import sys, glob
from PIL import Image
fs = sys.argv[2:]; ims = [Image.open(f).resize((640, 360)) for f in fs]
sh = Image.new('RGB', (1280, 360 * ((len(ims) + 1) // 2)))
for i, im in enumerate(ims): sh.paste(im, ((i % 2) * 640, (i // 2) * 360))
sh.save(sys.argv[1])
