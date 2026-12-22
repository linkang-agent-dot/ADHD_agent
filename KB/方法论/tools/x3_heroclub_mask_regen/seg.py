import onnxruntime as ort, numpy as np, sys
from PIL import Image
sess=ort.InferenceSession(r"C:\Users\linkang\.cache\segformer_clothes\model.onnx",providers=["CPUExecutionProvider"])
def parse(rgb, alpha):
    a=np.array(alpha)>128; ys,xs=np.where(a); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    pad=20; y0=max(0,y0-pad);x0=max(0,x0-pad);y1=min(a.shape[0],y1+pad);x1=min(a.shape[1],x1+pad)
    crop=rgb.crop((x0,y0,x1,y1)); W,H=crop.size
    # keep aspect: tall image -> 512 wide? use 512x(512*H/W) rounded to 32
    h=int(round(768/32))*32; w=int(round(768*W/H/32))*32
    x=np.array(crop.resize((w,h),Image.BILINEAR)).astype(np.float32)/255
    x=(x-[0.485,0.456,0.406])/[0.229,0.224,0.225]; x=x.transpose(2,0,1)[None].astype(np.float32)
    lg=sess.run(None,{sess.get_inputs()[0].name:x})[0][0]
    lab=lg.argmax(0).astype(np.uint8); lab=np.array(Image.fromarray(lab).resize((W,H),Image.NEAREST))
    full=np.zeros(a.shape,np.uint8); full[y0:y1,x0:x1]=lab; return full,a
if __name__=="__main__":
    f=Image.open(sys.argv[1]).convert("RGB"); c=f.crop((0,0,810,1080)); al=f.crop((810,0,1620,1080)).convert("L")
    lab,a=parse(c,al)
    pal=np.random.RandomState(3).randint(40,255,(18,3)); pal[0]=0
    vis=pal[lab]*a[...,None]; Image.fromarray(np.hstack([np.array(c),vis.astype(np.uint8)])).resize((810,540)).save(sys.argv[2])
    print({i:int((lab[a]==i).sum()) for i in range(18) if (lab[a]==i).sum()})
