import cv2,numpy as np,glob,os,json
from PIL import Image
F=r'C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\英雄换装_圣诞皮肤规划_20261125\区分度改稿_20261126\gpt优化_sbs_20261126\_FINAL_圣诞双至尊资源整理'
def bounds(a):
    n,lab,st,_=cv2.connectedComponentsWithStats((a>32).astype(np.uint8),8);keep=[i for i in range(1,n) if st[i,4]>=25];m=np.isin(lab,keep);ys,xs=np.where(m);return [int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
out={}
for p in sorted(glob.glob(F+r'\0*\06_*\*.mp4')):
    c=cv2.VideoCapture(p);n=int(c.get(7));fr=[]
    for k in [0,n//2,n-1]:
        c.set(1,k);ok,f=c.read();fr.append(cv2.cvtColor(f,cv2.COLOR_BGR2RGB))
    c.release();bs=[bounds(f[:,810:,0]) for f in fr]
    name=os.path.basename(p);out[name]={'n':n,'bounds':bs}
    th=[]
    for f in fr:
        a=f[:,810:,0:1].astype(float)/255;comp=(f[:,:810]*a+np.array([185,154,120])*(1-a)).astype(np.uint8);th.append(cv2.resize(comp,(270,360)))
    Image.fromarray(np.concatenate(th,1)).save('qa/existing/'+name.replace('.mp4','.jpg'))
    print(name,n,bs)
json.dump(out,open('qa/existing/bounds.json','w'),indent=1)
