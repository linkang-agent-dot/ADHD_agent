import json,cv2,sys,hashlib,shutil,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
d=Path(__file__).resolve().parent
p=d/'takes'/sys.argv[1]
o=d/'交付'
o.mkdir(exist_ok=True)
frames=sorted(p.glob('f_*.jpg'))
ts=np.array([int(f.stem[2:]) for f in frames])
log=[json.loads(l) for l in (p/'actions.jsonl').read_text(encoding='utf8').splitlines()]
hits=miss=0
balance=np.zeros(3,dtype=int)
rows=[]
last=[0]*4
for a in log:
 n,t,h,c,m,phase,tier,meters,g,k,grants,balances,url,v,pose,stage,age=a
 if n=='Buy':
  hits+=1
  assert (int(h),int(c),g)==(hits,999*hits-500,str(miss==9))
  x=[1,2,3,5,10][int(tier)]
  if miss==9:assert x==10
  miss=0 if x==10 else miss+1
  assert int(m)==miss
  drop=np.array([10,2,1])*x
  balance+=drop
  rows.append([hits,499 if hits==1 else 999,x,int(meters),g,drop.tolist(),round(float(t)-ts[0]/1000,2)])
 assert list(map(int,balances.split(',')))==balance.tolist()
 cur=list(map(int,grants.split(',')))
 assert cur==[int(f>=1) for f in cur]
 if cur!=last:
  assert n.startswith('Award') and int(h)==[3,5,8,11][int(n[-1])]
  last=cur
 if int(k)>0:assert url.endswith(['','entry.mp4','whisper.mp4','cap.mp4'][int(k)])
assert hits==11 and last==[1]*4 and sum(r[1] for r in rows)==10489
assert sum(a[0]=='Continue' for a in log)==11 and sum(a[0]=='Skip' for a in log)==2
v=cv2.VideoCapture(str(p/'unity.mp4'));fps=v.get(5)
count=0;diffs=[];prev=None
while True:
 ok,f=v.read()
 if not ok:break
 count+=1;sm=cv2.resize(f,(90,160))
 if prev is not None:diffs.append(cv2.absdiff(prev,sm).mean())
 prev=sm
assert count>0 and abs(count/fps-np.ptp(ts)/1000)<.6
report=dict(take=str(p),sourceFrames=len(ts),sourceFPS=round((len(ts)-1)*1000/np.ptp(ts),3),maxGapMs=int(np.diff(ts).max()),decoded=count,fps=fps,seconds=count/fps,rows=rows,totals=balance.tolist(),grants=last)
print(report)
(o/'验证.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
def get(idx):return Image.open(frames[idx]).transpose(Image.Transpose.FLIP_TOP_BOTTOM).convert('RGB')
def nearest(s):return np.argmin(abs(ts-s*1000))
shots=o/'原始竖屏';shots.mkdir(exist_ok=True)
def save(idx,n):
 im=get(idx);im.save(shots/(n+'.png'))
 return im
idle=save(nearest(ts[0]/1000+.8),'01_球场待机')
for r in rows:
 for j,delta in enumerate([.48,.89,1.14]):
  if r[0]==1:save(nearest(ts[0]/1000+r[-1]+delta),['蓄力','触球','升空'][j])
for a in log:
 if a[0]=='Continue':save(nearest(float(a[1])-.6),'结算%02d'%int(a[2]))
def thumb(im):
 return np.asarray(im.resize((54,96)),dtype=float)[10:85]
def match(k,i,n):
 clip=['','entry','whisper','cap'][k]
 v=cv2.VideoCapture(str(d/(clip+'.mp4')));v.set(1,i)
 target=thumb(Image.fromarray(cv2.cvtColor(v.read()[1],cv2.COLOR_BGR2RGB)))
 start=max(float(a[1]) for a in log if a[0]=='Award'+str(k))
 ids=np.where((ts>=1000*(start+max(0,i/24-.35)))&(ts<=1000*(start+i/24+1.6)))[0]
 err,index=min((np.abs(thumb(get(j))-target).mean(),j) for j in ids)
 print(n,err,index);return save(index,n)
ims=[Image.open(d.parent/'marref.png').convert('RGB'),idle,match(1,0,'02_皮肤获得'),match(2,63,'03_耳语'),match(3,93,'04_摘帽'),match(3,139,'05_递帽')]
for j,im in enumerate(ims):im.thumbnail((270,480));im.save(o/('view%d.jpg'%j))
shutil.copy2(p/'unity.mp4',o/'星光全垒打_Unity实录.mp4')
shutil.copy2(p/'actions.jsonl',o/'操作.jsonl')
