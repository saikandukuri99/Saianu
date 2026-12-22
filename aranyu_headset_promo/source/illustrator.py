"""Builds the Illustrator artwork: outlined, layered vectors. SVG per artboard + one PDF-compatible .ai with 4 artboards.
usage: illustrator.py OUTDIR [headset_cutout.png]"""
import sys,os,base64,io
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import cairosvg; from pypdf import PdfReader,PdfWriter
H=os.path.dirname(os.path.abspath(__file__)); F=lambda n:TTFont(f'{H}/../fonts/{n}.woff2')
FT={'M':F('marcellus-latin-400-normal'),'6':F('manrope-latin-600-normal'),'3':F('manrope-latin-300-normal'),'3x':F('manrope-latin-ext-300-normal'),'5':F('manrope-latin-500-normal')}
def text(s,x,y,size,font='M',track=0,anchor='l'):
    f=FT[font]; gs=f.getGlyphSet(); cm=f.getBestCmap(); k=size/f['head'].unitsPerEm; hm=f['hmtx']
    w=sum(hm[cm[ord(c)]][0]*k+track*size for c in s)-track*size
    x-= {'l':0,'c':w/2,'r':w}[anchor]; d=[]
    for c in s:
        g=cm[ord(c)]; p=SVGPathPen(gs,ntos=lambda v:f'{v:.2f}'); gs[g].draw(TransformPen(p,(k,0,0,-k,x,y))); d.append(p.getCommands()); x+=hm[g][0]*k+track*size
    return ''.join(d),w
def mark(x,y,s,col): return (f'<g id="Mark"><path fill="none" stroke="{col}" stroke-width="{.17*s:.2f}" stroke-linecap="round" stroke-linejoin="round" d="M{x-.72*s:.2f},{y+s:.2f}L{x-.06*s:.2f},{y-.9*s:.2f}Q{x},{y-1.06*s:.2f} {x+.06*s:.2f},{y-.9*s:.2f}L{x+.72*s:.2f},{y+s:.2f}"/><circle cx="{x}" cy="{y+.52*s:.2f}" r="{.17*s:.2f}" fill="{col}"/></g>')
T=lambda id,s,x,y,z,col,**k:f'<path id="{id}" fill="{col}" d="{text(s,x,y,z,**k)[0]}"/>'
INK,CR,CH,BR,GR='#0b1f1a','#f3e6d2','#d8b083','#8a5a2c','#1a5c4a'
def svg(w,h,body): return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>'
def logo(bg,fg,mk): return svg(1200,800,f'<rect id="Background" width="1200" height="800" fill="{bg}"/>'+mark(600,290,95,mk)+T('Wordmark','ARANYU',600,565,150,fg,track=.09,anchor='c'))
def sheet():
    b=f'<rect id="Background" width="1200" height="800" fill="{CR}"/>'+T('Title','Aranyu palette and type',80,120,54,INK)
    for i,(n,c) in enumerate((('Forest ink',INK),('Emerald',GR),('Champagne',CH),('Bronze',BR),('Cream','#fffaf0'))):
        x=80+i*210; b+=f'<g id="{n}"><rect x="{x}" y="180" width="190" height="220" fill="{c}"/>'+T('n',n,x,440,22,INK,font='6')+T('h',c.upper(),x,470,20,INK,font='5')+'</g>'
    return svg(1200,800,b+T('Display','Marcellus for headlines',80,610,72,INK)+T('Text','Manrope for prices, buttons and small text',80,690,34,INK,font='5'))
def poster(png):
    b='<defs><radialGradient id="g" cx=".62" cy=".36" r=".8"><stop offset="0" stop-color="#fffaf0"/><stop offset="1" stop-color="#e6d6bc"/></radialGradient></defs><rect id="Background" width="1080" height="1350" fill="url(#g)"/>'
    if png: b+=f'<image id="Headset_render" x="140" y="150" width="800" height="800" xlink:href="data:image/png;base64,{base64.b64encode(open(png,"rb").read()).decode()}"/>'
    b+=mark(100,105,28,INK)+T('Wordmark','ARANYU',145,133,72,INK,track=.09)
    b+=T('Offer','Best offer',76,1050,84,BR); b+='<g id="Price">'+T('Rupee','₹',72,1202,108,INK,font='3x')+T('Amount','1999',150,1236,190,INK,font='6',track=-.03)+T('Suffix','/-',150+text('1999',0,0,190,'6',-.03)[1]+12,1236,108,INK,font='3')+'</g>'
    b+=f'<g id="Button"><rect x="716" y="1150" width="290" height="92" rx="46" fill="{INK}"/>'+T('Label','Order now',861,1209,36,CR,font='6',anchor='c')+'</g>'
    return svg(1080,1350,b)
o=sys.argv[1]; os.makedirs(o,exist_ok=True); png=sys.argv[2] if len(sys.argv)>2 else None
A={'01_logo_light':logo('#fffaf0',INK,BR),'02_logo_dark':logo(INK,CR,CH),'03_palette_type':sheet(),'04_offer_poster':poster(png)}
W=PdfWriter()
for n,s in A.items():
    open(f'{o}/{n}.svg','w').write(s); W.append(PdfReader(io.BytesIO(cairosvg.svg2pdf(bytestring=s.encode()))))
W.write(f'{o}/Aranyu_brand_artwork.ai')
