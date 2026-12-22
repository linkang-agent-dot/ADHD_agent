import json,glob,os,numpy as np
from PIL import Image
F=json.load(open('faces2.json'));J=json.load(open('judge.json'));T=json.load(open('table.json',encoding='utf-8'))
AR=358/431; BADGE=273/431; NP=357/431; M=0.04
def best(fs): return max(fs,key=lambda f:f[4]) if fs else None
def edges(b):
    t=b=False;l=r=False
    return
# reference from normal skins (default window 125,0,358,431)
ref_h=[];ref_cy=[]
for r in T:
    if r['结论']!='正常':continue
    b=r['视频文件'][:-4]
    for fs in F[b]:
        f=best(fs)
        if f: ref_h.append(f[3]/431); ref_cy.append((f[1]+f[3]/2)/431)
RH=float(np.median(ref_h)); RCY=float(np.median(ref_cy))
print('ref face h(norm)',round(RH,3),'ref face cy',round(RCY,3))
def touch(b):
    res=dict(top=False,bottom=False,left=False,right=False)
    for p in sorted(glob.glob(f'f/{b}/*.png')):
        a=np.asarray(Image.open(p).convert('L'));w=a.shape[1]//2;al=a[:,w:]>60
        res["top"]|=bool(al[0:3].any());res["bottom"]|=bool(al[-3:].any());res["left"]|=bool(al[:,0:3].any());res["right"]|=bool(al[:,-3:].any())
    return res
out={}
EXTRA=['104004','103504','104703','104302','104503','104404']
HEAD_MARGIN={'100803':0.03,'104703':0.03}
AT_OVERRIDE={'104703':72}  # 头冠顶：只看脸附近的列、排除第5~8s弓和特效扫过，取3~4s/9~12s 的头冠最高点  # 头顶(含发髻)整段循环离卡片上沿留余量，比例=窗口高
def alpha_top(b):
    t=[]
    for p in sorted(glob.glob(f'f/{b}/*.png')):
        a=np.asarray(Image.open(p).convert('L'));w=a.shape[1]//2;al=a[:,w:]>60;t.append(int(np.where(al.any(1))[0].min()))
    return min(t)
for r in T:
    if r['皮肤ID'] not in EXTRA:continue
    b=r['视频文件'][:-4];fr=[best(fs) for fs in F[b]]
    faces=[f for f in fr if f]; tc=touch(b)
    fx0=min(f[0] for f in faces);fx1=max(f[0]+f[2] for f in faces);fy0=min(f[1] for f in faces);fy1=max(f[1]+f[3] for f in faces)
    mh=float(np.median([f[3] for f in faces]))
    AT=AT_OVERRIDE.get(r['皮肤ID']) or (alpha_top(b) if r['皮肤ID'] in HEAD_MARGIN else 0)
    sol=None
    for H in np.arange(250,1600,2.0):   # window height in video px (default 431)
        W=H*AR
        # x interval for wx0
        lo=fx1-(1-M)*W; hi=fx0-M*W
        if tc['left']: lo=max(lo,0)
        if tc['right']: hi=min(hi,608-W)
        # y interval for wy0
        ylo=fy1-(BADGE-0.03)*H; yhi=fy0-M*H
        if tc['top']: yhi=min(yhi,0) if False else yhi; ylo=max(ylo,0) if tc['top'] else ylo
        if tc['bottom']: ylo=max(ylo,1080-NP*H)
        if r['皮肤ID'] in HEAD_MARGIN: yhi=min(yhi,AT-HEAD_MARGIN[r['皮肤ID']]*H)  # video bottom edge must be hidden under nameplate
        if lo<=hi and ylo<=yhi:
            # targets
            zt=(mh/H)
            if zt>RH*1.15 and H<431: continue  # don't zoom in beyond reference
            cx=(fx0+fx1)/2; wx=min(max(cx-W/2,lo),hi)
            cy=float(np.median([f[1]+f[3]/2 for f in faces])); wy=min(max(cy-RCY*H,ylo),yhi)
            sol=dict(H=float(H),W=float(W),wx0=float(wx),wy0=float(wy));break
    if not sol: out[r['皮肤ID']]=dict(video=b,fail=True,touch=tc);continue
    z=431/sol['H']
    ax=-340-(sol['wx0']-304)*1.9*z; ay=768+60+(sol['wy0']-540)*1.9*z
    sol.update(video=b,zoom=round(z,4),scale=round(z,3),offsetX=round(ax-0,1),offsetY=round(ay-(-250),1),anchoredY=round(ay,1),face_h_vs_ref=round((mh/sol['H'])/RH,2),touch=tc)
    out[r['皮肤ID']]=sol
    print(r['皮肤ID'],b,'scale',sol['scale'],'offX',sol['offsetX'],'offY',sol['offsetY'],'faceSize/ref',sol['face_h_vs_ref'],tc)
json.dump(out,open('fit_pick6.json','w'),indent=1)
