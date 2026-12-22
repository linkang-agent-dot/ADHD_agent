import onnxruntime as ort, numpy as np
from PIL import Image
_s=None
def pose(rgb, a):
    global _s
    if _s is None: _s=ort.InferenceSession(r"C:\Users\linkang\.cache\vitpose\model.onnx",providers=["CPUExecutionProvider"])
    ys,xs=np.where(a); cx,cy=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2
    h=(ys.max()-ys.min())*1.1; w=h*192/256; h=max(h,(xs.max()-xs.min())*1.1*256/192); w=h*192/256
    box=(cx-w/2,cy-h/2,cx+w/2,cy+h/2)
    crop=rgb.crop(tuple(int(v) for v in box)).resize((192,256),Image.BILINEAR)
    x=(np.array(crop).astype(np.float32)/255-[0.485,0.456,0.406])/[0.229,0.224,0.225]
    hm=_s.run(None,{_s.get_inputs()[0].name:x.transpose(2,0,1)[None].astype(np.float32)})[0][0]
    K=[]
    for k in range(hm.shape[0]):
        i=hm[k].argmax(); yy,xx=divmod(i,hm.shape[2])
        K.append((box[0]+(xx+0.5)/hm.shape[2]*w, box[1]+(yy+0.5)/hm.shape[1]*h, float(hm[k].max())))
    return K
if __name__=="__main__":
    from PIL import ImageDraw
    f=Image.open("f0.png").convert("RGB"); c=f.crop((0,0,810,1080)); a=np.array(f.crop((810,0,1620,1080)).convert("L"))>128
    K=pose(c,a); d=ImageDraw.Draw(c)
    for i,(x,y,s) in enumerate(K):
        d.ellipse((x-6,y-6,x+6,y+6),fill=(255,0,0) if i in(5,7,9) else (0,0,255) if i in (6,8,10) else (0,255,0)); print(i,round(x),round(y),round(s,2))
    for p,q in [(5,7),(7,9),(6,8),(8,10)]: d.line((K[p][:2],K[q][:2]),fill=(255,255,0),width=4)
    c.resize((405,540)).save("pose_vis.png")
