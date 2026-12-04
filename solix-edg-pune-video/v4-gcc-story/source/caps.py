import json
tl = json.load(open('timeline.json'))
def ts(t, ass=True):
    h=int(t//3600); m=int(t%3600//60); s=t%60
    return f"{h}:{m:02d}:{s:05.2f}" if ass else f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s-int(s))*1000)):03d}"
ev=[]
for l in tl['lines']:
    w=l['text'].split(); n=max(1,-(-len(w)//9)); per=-(-len(w)//n)
    chunks=[' '.join(w[i:i+per]) for i in range(0,len(w),per)]
    tot=sum(len(c) for c in chunks); t=l['start']
    for c in chunks:
        d=(l['end']-l['start'])*len(c)/tot; ev.append([t,t+d+.25,c]); t+=d
for i in range(len(ev)-1): ev[i][1]=min(ev[i][1], ev[i+1][0]-.02)
head=open('../v3/captions.ass').read().split('[Events]')[0]
with open('captions.ass','w') as f:
    f.write(head+'[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n')
    for a,b,c in ev: f.write(f"Dialogue: 0,{ts(a)},{ts(b)},Cap,,0,0,0,,{{\\fad(80,60)}}{c}\n")
with open('captions.srt','w') as f:
    for i,(a,b,c) in enumerate(ev,1): f.write(f"{i}\n{ts(a,False)} --> {ts(b,False)}\n{c}\n\n")
print(len(ev))
