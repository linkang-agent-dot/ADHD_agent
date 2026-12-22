from PIL import Image,ImageDraw,ImageFont
import json,glob,os
J=json.load(open('judge.json'));S=json.load(open('skins.json',encoding='utf-8'))
v2s={}
for s in S.values():
    for p in set(s['path'].values()): v2s.setdefault(p.split('/')[-1][:-4],[]).append(s)
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',14)
TW,TH=150,181  # tile = crop 358x431 scaled
def tile(b,i,r):
    im=Image.open(f'f/{b}/{i+1:02d}.png').convert('RGB');w=im.width//2
    col=im.crop((0,0,w,im.height));al=im.crop((w,0,im.width,im.height)).convert('L')
    bg=Image.new('RGB',col.size,(210,170,140));bg.paste(col,(0,0),al)
    d=ImageDraw.Draw(bg)
    d.rectangle((0,357,608,1080),fill=(90,60,40));d.rectangle((241,273,367,409),outline=(255,0,255),width=4)
    if r[2]: x,y,ww,hh=r[2][:4];d.rectangle((x,y,x+ww,y+hh),outline=(0,255,0) if r[1]=='ok' else (255,0,0),width=4)
    t=bg.crop((125,0,483,431)).resize((TW,TH));ImageDraw.Draw(t).text((3,2),f'{i}s',fill=(255,255,0),font=font)
    return t
names=sorted(J,key=lambda b:min(int(s['id']) for s in v2s[b]))
per=12
for k in range(0,len(names),per):
    grp=names[k:k+per];maxn=max(len(J[b]) for b in grp)
    out=Image.new('RGB',(220+maxn*(TW+3),len(grp)*(TH+4)),(25,25,25));d=ImageDraw.Draw(out)
    for r,b in enumerate(grp):
        ss=v2s[b];bad=[x for x in J[b] if x[1]!='ok']
        d.text((4,r*(TH+4)+10),'\n'.join(f"{s['id']} {s['name']}" for s in ss)+f"\n{b}\n异常帧 {len(bad)}/{len(J[b])}",fill=(255,120,120) if bad else (200,255,200),font=font)
        for i,rr in enumerate(J[b]): out.paste(tile(b,i,rr),(220+i*(TW+3),r*(TH+4)))
    out.save(f'sheet_{k//per:02d}.png')
print(len(names))
