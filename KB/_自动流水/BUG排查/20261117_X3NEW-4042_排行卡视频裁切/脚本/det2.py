import cv2,glob,os,json,numpy as np
M='../models/yunet.onnx'
res={}
for d in sorted(glob.glob('f/*')):
    b=os.path.basename(d);res[b]=[]
    for p in sorted(glob.glob(d+'/*.png')):
        im=cv2.imread(p);w=im.shape[1]//2;col=im[:,:w].copy();al=cv2.cvtColor(im[:,w:],cv2.COLOR_BGR2GRAY)
        col[al<60]=(140,170,210)   # flatten bg
        det=cv2.FaceDetectorYN.create(M,'',(col.shape[1],col.shape[0]),0.6,0.3,50)
        _,f=det.detect(col)
        fs=[] if f is None else [[int(v) for v in r[:4]]+[float(r[-1])] for r in f]
        res[b].append(fs)
json.dump(res,open('faces2.json','w'))
print('frames',sum(len(v) for v in res.values()),'noface',sum(1 for v in res.values() for x in v if not x))
