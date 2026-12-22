import sys, numpy as np, cv2
from PIL import Image
sys.path.insert(0,".")
from seg import parse
from pose import pose
RED,GRN,BLU=(255,0,0),(0,255,0),(0,0,255)
def seg_dist(P,A,B):
    A=np.array(A);B=np.array(B);d=B-A;L=(d*d).sum()+1e-6
    t=np.clip(((P-A)*d).sum(-1)/L,0,1); Q=A+t[...,None]*d; return np.sqrt(((P-Q)**2).sum(-1))
def build(frame_png, old_mask_png):
    f=Image.open(frame_png).convert("RGB"); W=f.width//2
    c=f.crop((0,0,W,f.height)); a=np.array(f.crop((W,0,2*W,f.height)).convert("L"))>128
    lab,_=parse(c,Image.fromarray((a*255).astype(np.uint8)))
    K=pose(c,a); H,Wd=a.shape
    yy,xx=np.mgrid[0:H,0:Wd]; P=np.stack([xx,yy],-1).astype(np.float32)
    sw=np.hypot(K[5][0]-K[6][0],K[5][1]-K[6][1]); r=max(18,0.24*sw)
    hand=np.zeros(a.shape,bool); armdist=np.full(a.shape,1e9)
    for s_,e,w in [(5,7,9),(6,8,10)]:
        S=np.array(K[s_][:2]);E=np.array(K[e][:2]);Wr=np.array(K[w][:2])
        S2=S+(E-S)*0.18; tip=Wr+(Wr-E)*0.45
        dist=np.minimum(seg_dist(P,S2,E),np.minimum(seg_dist(P,E,Wr),seg_dist(P,Wr,tip)))
        armdist=np.minimum(armdist,dist); hand|=dist<r
    hand|=np.isin(lab,[14,15]) & (armdist<r*2.2)
    hand&=a
    def comps(m):
        n,l,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8),8); return n,l,st
    # 脸部锚点：鼻/眼/耳
    anchors=[(int(K[i][0]),int(K[i][1])) for i in range(5) if K[i][2]>0.3]
    def touching_face(m, rad):
        n,l,st=comps(m); keep=np.zeros_like(m)
        for i in range(1,n):
            comp=l==i
            for (x,y) in anchors:
                y0,y1=max(0,y-rad),y+rad; x0,x1=max(0,x-rad),x+rad
                if comp[y0:y1,x0:x1].any(): keep|=comp; break
        return keep
    headlab=np.isin(lab,[1,2,3,11]) & ~hand
    head=touching_face(headlab, int(r))
    # 头饰：脖子线以上、非手、与脸连通的轮廓都算头（帽子/头盔/兔耳/头冠）
    neck_y=min(K[5][1],K[6][1]) - 0.12*sw
    above=a & ~hand & (yy<neck_y)
    head|=touching_face(above|head, int(r)) & (above|head)
    # 脖子线以上、不连脸但挨着手的块（彩球/扛着的武器）=手
    rest=above & ~head
    n,l,st=comps(rest); hd=cv2.dilate(hand.astype(np.uint8),np.ones((7,7),np.uint8))>0
    for i in range(1,n):
        comp=l==i
        if (comp&hd).any(): hand|=comp
    def clean(m,minpx):
        n,l,st=comps(m); out=np.zeros_like(m)
        for i in range(1,n):
            if st[i,4]>=minpx: out|=l==i
        return out
    hand=clean(hand&~head,400)
    part=np.full(a.shape,2,np.uint8); part[hand]=3; part[head]=1   # 1头 2身 3手
    old=Image.open(old_mask_png); om=np.array(old.convert("RGB"))
    sil=om.sum(2)>0
    pr=cv2.resize(part,(om.shape[1],om.shape[0]),interpolation=cv2.INTER_NEAREST)
    pr=cv2.medianBlur(pr,5)
    out=np.zeros_like(om); out[sil&(pr==1)]=RED; out[sil&(pr==2)]=GRN; out[sil&(pr==3)]=BLU
    out[sil&(pr==0)]=GRN
    img=Image.fromarray(out)
    if old.mode=="RGBA": img=img.convert("RGBA")
    return img, c, K
if __name__=="__main__":
    img,c,K=build(sys.argv[1],sys.argv[2]); img.save(sys.argv[3])
    ov=Image.blend(c,img.convert("RGB").resize(c.size,Image.NEAREST),0.45)
    o=Image.new("RGB",(c.width*2,c.height)); o.paste(c,(0,0)); o.paste(ov,(c.width,0)); o.resize((c.width,c.height//2)).save(sys.argv[4])
