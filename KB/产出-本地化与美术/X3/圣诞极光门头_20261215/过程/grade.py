from pathlib import Path
from PIL import Image
import numpy as np, cv2, json
D=Path('成品');W=Path('过程');B=Path('_v2_木板亮色/成品')
def load(p):return np.asarray(Image.open(p).convert('RGBA')).copy()
bg=load(B/'img_Activity_xmas26_visit_bg.png')
def ease(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
def icefill(n,p):
 h,w=p.shape[:2];y,x=np.mgrid[:h,:w].astype('float32')
 if n.endswith('bg'):
    points=[(253,293),(284,293),(299,307),(317,315),(328,320),(328,339),(325,342),(327,362),(214,362),(215,343),(212,340),(212,320),(222,314),(239,309)]
    t=(y-294)/66;u=x-270;f=361
 elif n.endswith('pack'):
    points=[(178,151),(190,151),(205,163),(218,171),(218,187),(221,193),(147,193),(150,187),(148,172),(162,164)]
    t=(y-151)/42;u=(x-184)*1.52;f=193
 else:
    points=[(114,147),(130,147),(150,157),(158,164),(158,180),(175,196),(119,210),(117,200),(108,191),(104,178),(111,169),(111,153)]
    t=(y-146-.32*(x-122))/43;u=(x-126-.27*(y-153))*1.85;f=182
 mask=np.zeros((h,w),np.uint8);cv2.fillPoly(mask,[np.array(points,np.int32)],255)
 blend=cv2.GaussianBlur(mask.astype('float32')/255,(5,5),.68)*ease(t*4)
 # The GPT ice field has a reflected pool of warm light below the doorway.
 v=np.clip(t,0,1)
 ice=cv2.remap(bg[:,:,:3],(270+u*1.47).astype('float32'),(463-90*v).astype('float32'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT).astype('float32')
 surf=p[:,:,:3].astype('float32')
 warm=cv2.GaussianBlur(surf,(0,0),3.4)
 ice=cv2.GaussianBlur(ice,(3,3),.64)
 reflect=.58*np.exp(-(u/(11+v*23))**2)+.12
 front=ice*(1-reflect[:,:,None])+warm*reflect[:,:,None]
 floor=warm*(1-ease((v-.04)/.90)[:,:,None])+front*ease((v-.04)/.90)[:,:,None]
 if n.endswith('bg'):
    join=ease((y-343)/18)[:,:,None]
    floor=floor*(1-join)+cv2.remap(bg[:,:,:3],x,(363+np.maximum(361-y,0)*.62).astype('float32'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)*join
 if n.endswith('_3'):
    # The triangular foreground deck projected past the side steps. End the view at the inner hall.
    edge=y-(179.4-.247*(x-107))
    keep=1-ease((edge-.1)/1.05)
    m=(x>=106)&(x<175)&(y>172)&(x<159+.99*(y-181))&(x>np.minimum(119,105+.49*(y-178))) 
    cut=ease((159.4+.99*(y-181)-x)/1.35)*ease((x-np.minimum(118.6,105.1+.49*(y-178)))/1.4)*ease((175.5-x)/1.3)
    p[:,:,3]=np.rint(p[:,:,3]*(1-cut*(1-keep))).astype('uint8')
 p[:,:,:3]=np.rint(surf*(1-blend[:,:,None])+floor*blend[:,:,None]).astype('uint8')
 return p
def hsv(rgb):return cv2.cvtColor(np.ascontiguousarray(rgb[:,:,:3],np.float32)/255,cv2.COLOR_RGB2HSV)
def grade(n,orig):
 p=orig.copy()
 if n.endswith(('visit_bg','visit_pack','26_3')):p=icefill(n,p)
 before=hsv(orig);a=hsv(p)
 h,s,v=a.transpose(2,0,1);y,x=np.mgrid[:h.shape[0],:h.shape[1]]
 def oval(cx,cy,rx,ry):
    return 1-ease((np.hypot((x-cx)/rx,(y-cy)/ry)-.94)/.20)
 gold=ease((h-3)/14)*ease((72-h)/16)*ease((v-.46)/.36)*ease(s/.24)
 light=np.zeros_like(s)
 if 'Skin16' in n:
    cell=y//256*4+x//256
    if 'Door' in n:light[np.isin(cell,[4,7,8])]=1
    else:light[np.isin(cell,[7,8])]=1;light=np.maximum(light,oval(128,384,83,81))
    light=np.maximum(light,.42*gold*np.isin(cell,[5,10]))
 elif 'Furniture_' in n:
    if 'Floor' in n:light=oval(512,512,92,92)
    else:light=ease((v-.66)/.33)*.55
 else:
    if n.endswith('bg'):light=np.maximum.reduce([oval(270,99,77,47),oval(270,144,36,36),gold*ease((395-y)/34),ease((v-.83)/.16)*ease((399-y)/30)*ease((y-320)/30)])
    elif n.endswith('pack'):light=np.maximum.reduce([oval(184,44,43,27),oval(184,74,24,24),gold])
    elif n.endswith('26_3'):light=np.maximum.reduce([oval(128,62,42,31),oval(141,100,21,21),gold*ease((181-y)/30)])
    elif n.endswith('invitation'):light=oval(120,103,42,42)
    else:light=ease((v-.78)/.22)*.46
 # Relative targets use the original opaque pixels; protected cells never participate in the cut.
 active=(p[:,:,3]>=128)&(orig[:,:,3]>=128)
 light=np.clip(light,0,1).astype('float32')
 for chan,tgt in ((2,.126),(1,.114)):
    current=a[:,:,chan];avg=before[:,:,chan][active].mean()
    weight=(1-light)*(1 if chan==1 else .90+.1*ease((v-.1)/.48))
    scale=(current[active].mean()-avg*(1-tgt))/(current*weight)[active].mean()
    current*=1-np.clip(scale,0,.216)*weight
 p[:,:,:3]=np.clip(np.rint(cv2.cvtColor(a,cv2.COLOR_HSV2RGB)*255),0,255).astype('uint8')
 lock=(light>=.9999)&active
 after=hsv(p)
 dif=[round(float((1-after[:,:,c][active].mean()/before[:,:,c][active].mean())*100),2) for c in [2,1]]
 core=round(float(np.mean(abs(after[:,:,2][lock]-before[:,:,2][lock]))*255),3) if lock.any() else None
 if 'Skin16' in n:assert np.array_equal(p[:,:,:3][lock],orig[:,:,:3][lock])
 Image.fromarray(p if orig[:,:,3].min()<255 else p[:,:,:3]).save(D/(n+'.png'))
 print(n,*dif,core)
 return [*dif,core]
rows={f.stem:grade(f.stem,load(f)) for f in sorted(B.glob('*.png')) if not f.name.startswith('render')}
(W/'hsv.json').write_text(json.dumps(rows,indent=2),'utf8')

