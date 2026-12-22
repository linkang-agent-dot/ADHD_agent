import json,numpy as np
from PIL import Image,ImageDraw,ImageFont
F=json.load(open('faces2.json'));FIT=json.load(open('fit_screen.json'));T=json.load(open('table.json',encoding='utf-8'))
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',14)
def best(fs): return max(fs,key=lambda f:f[4]) if fs else None
def judge(f,win):
    # same rules as judge.py, in the 358x431 card window space
    wx0,wy0,W,H=win;k=431/H
    if not f:return 'NOFACE',None
    x=(f[0]-wx0)*k;y=(f[1]-wy0)*k;w=f[2]*k;h=f[3]*k;why=[]
    if x<2 or x+w>356: why.append('side')
    if y<2: why.append('top')
    if y+h>357: why.append('nameplate')
    elif y+h-0.25*h>273 and x+w>116 and x<242: why.append('badge')
    return (','.join(why) or 'ok'),(x,y,w,h)
def render(b,i,win,res,box):
    wx0,wy0,W,H=win
    im=Image.open(f'f/{b}/{i+1:02d}.png').convert('RGB');w=im.width//2
    col=im.crop((0,0,w,im.height));al=im.crop((w,0,im.width,im.height)).convert('L')
    rgba=col.convert('RGBA');rgba.putalpha(al)
    big=Image.new('RGBA',(3000,4000),(0,0,0,0));big.paste(rgba,(1200,1200))
    crop=big.crop((int(1200+wx0),int(1200+wy0),int(1200+wx0+W),int(1200+wy0+H))).resize((358,431))
    bg=Image.new('RGBA',(358,431),(210,170,140,255));bg.alpha_composite(crop);bg=bg.convert('RGB');d=ImageDraw.Draw(bg)
    d.rectangle((0,357,358,431),fill=(90,60,40));d.rectangle((116,273,242,409),outline=(255,0,255),width=3)
    if box: x,y,ww,hh=box;d.rectangle((x,y,x+ww,y+hh),outline=(0,255,0) if res=='ok' else (255,0,0),width=3)
    t=bg.resize((150,181));ImageDraw.Draw(t).text((3,2),f'{i}s',fill=(255,255,0),font=font);return t
rows=[];summary={}
for r in T:
    if r['皮肤ID'] not in FIT:continue
    sid=r['皮肤ID'];fit=FIT[sid];b=fit['video']
    for tag,win in (('修前',(125,0,358,431)),('修后',(fit['wx0'],fit['wy0'],fit['W'],fit['H']))):
        res=[judge(best(fs),win) for fs in F[b]]
        bad=[i for i,x in enumerate(res) if x[0]!='ok']
        rows.append((sid,r['名字'],tag,b,win,res));summary.setdefault(sid,{})[tag]=bad
for k in range(0,len(rows),8):
    grp=rows[k:k+8];maxn=max(len(x[5]) for x in grp)
    out=Image.new('RGB',(230+maxn*153,len(grp)*185),(25,25,25));d=ImageDraw.Draw(out)
    for j,(sid,nm,tag,b,win,res) in enumerate(grp):
        bad=[i for i,x in enumerate(res) if x[0]!='ok']
        d.text((4,j*185+20),f'{sid} {nm}\n【{tag}】\n异常帧 {len(bad)}/{len(res)}'+(f"\nscale {FIT[sid]['scale']}\noffset ({FIT[sid]['offsetX']},{FIT[sid]['offsetY']})" if tag=='修后' else ''),fill=(255,120,120) if bad else (150,255,150),font=font)
        for i,(rr,box) in enumerate(res): out.paste(render(b,i,win,rr,box),(230+i*153,j*185))
    out.save(f'screen_{k//8:02d}.png')
json.dump(summary,open('screen_resim.json','w'),indent=1)
for s,v in summary.items(): print(s,'before',len(v['修前']),'after',v['修后'])
