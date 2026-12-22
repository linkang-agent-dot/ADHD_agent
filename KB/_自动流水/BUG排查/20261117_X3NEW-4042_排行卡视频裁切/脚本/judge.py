import json
F=json.load(open('faces2.json'));S=json.load(open('skins.json',encoding='utf-8'))
X0,X1,Y1,NP,BT,BX0,BX1=125,483,431,357,273,241,367
def main(fs):
    # pick largest box; dedupe overlapping
    return max(fs,key=lambda f:f[4]) if fs else None
out={}
for b,frames in F.items():
    rows=[]
    for i,fs in enumerate(frames):
        f=main(fs);t=i  # fps=1 -> frame i at t=i..i+1 (first frame t=0)
        if not f: rows.append((t,'NOFACE',None));continue
        x,y,w,h=f[:4];why=[]
        if x<X0+2 or x+w>X1-2: why.append('side')
        if y<2: why.append('top')
        if y+h>NP: why.append('nameplate')
        elif y+h-0.25*h>BT and x+w>BX0 and x<BX1: why.append('badge')
        rows.append((t,','.join(why) or 'ok',f))
    out[b]=rows
json.dump(out,open('judge.json','w'))
vid2skin={}
for s in S.values():
    for p in set(s['path'].values()): vid2skin.setdefault(p.split('/')[-1][:-4],[]).append(s['id'])
summ=[]
for b,rows in out.items():
    bad=[r for r in rows if r[1]!='ok']
    summ.append((len(bad),b,vid2skin.get(b),[(r[0],r[1]) for r in bad]))
for x in sorted(summ,reverse=True): print(x[0],len(out[x[1]]),x[1],x[2],x[3][:8])
