"""6 张点击遮罩 896x1200（红=头 绿=身 蓝=手 黑=忽略），照 101703 prepare_masks.py + finalize_click_masks.py。
草稿：在同套真实 idle 首帧（810x1080 左半）坐标里画区块；旧 810x1080 遮罩是整幅横带（头发标成手、晶球标成头），作废不沿用。
定稿：idle 是原样复制的，没有再归一化，所以 idle 的仿射=单位阵；草稿按 idle alpha 裁剪后 NEAREST 放到 896x1200，再按 Unity 导入(多数投票降采样到 R8)模拟验三区都在。"""
import cv2,json,hashlib,numpy as np
from pathlib import Path
from PIL import Image
R=Path(__file__).parent;P=R/'payload';O=R/'mask_final_qa';O.mkdir(exist_ok=True);D=R/'mask_draft';D.mkdir(exist_ok=True)
SEM_BODY=[(295,185),(495,185),(505,470),(300,470)];SEM_HANG=(250,410,300,512)
ELY_BODY=[(295,235),(490,235),(500,470),(300,470)];ELY_ORB=(195,115,302,292);ELY_HIP=(393,348,472,408);ELY_HEAD=(338,58,452,232)
Z={'101706':dict(hero='1017',head=(440,55,550,195),body=[(405,190),(615,190),(610,440),(420,440)],hands=[(372,455,432,545),(553,335,618,402)]),  # 传说：右手握剑柄、左手叉腰
   '104006':dict(hero='1040',head=(310,50,420,190),body=[(255,195),(495,195),(470,430),(300,430)],hands=[(322,178,398,242),(512,415,592,492)]),  # 传说：右手抚胸前领口、左手提裙
   '101707':dict(hero='1017',head=(335,48,455,192),body=SEM_BODY,hands=[SEM_HANG,(393,332,467,388)]),
   '101708':dict(hero='1017',head=(328,55,452,192),body=SEM_BODY,hands=[SEM_HANG,(403,343,472,402)]),
   '101709':dict(hero='1017',head=(325,50,450,188),body=SEM_BODY,hands=[SEM_HANG,(408,372,472,452)]),
   '104007':dict(hero='1040',head=ELY_HEAD,body=ELY_BODY,hands=[ELY_ORB,ELY_HIP]),
   '104008':dict(hero='1040',head=ELY_HEAD,body=ELY_BODY,hands=[ELY_ORB,ELY_HIP]),
   '104009':dict(hero='1040',head=ELY_HEAD,body=ELY_BODY,hands=[ELY_ORB,ELY_HIP])}
man=[];thumbs=[]
for sid,z in Z.items():
    hero=z['hero'];idle=P/f'RoleF{hero}_{sid}_idle_sbs.mp4';c=cv2.VideoCapture(str(idle));ok,f=c.read();c.release();rgb=cv2.cvtColor(f,cv2.COLOR_BGR2RGB);A=rgb[:,810:,0]
    m=np.zeros((1080,810,3),np.uint8);cv2.fillPoly(m,[np.array(z['body'],np.int32)],(0,255,0))
    for (x0,y0,x1,y1) in z['hands']:cv2.rectangle(m,(x0,y0),(x1,y1),(0,0,255),-1)
    x0,y0,x1,y1=z['head'];cv2.ellipse(m,((x0+x1)//2,(y0+y1)//2),((x1-x0)//2,(y1-y0)//2),0,0,360,(255,0,0),-1)
    Image.fromarray(m).save(D/f'{sid}_mask_draft_810x1080.png')
    m[A<=32]=0;full=cv2.resize(m,(896,1200),interpolation=cv2.INTER_NEAREST);sup=cv2.resize(A,(896,1200),interpolation=cv2.INTER_NEAREST);full[sup<=32]=0
    path=P/f'RoleF{hero}_{sid}_mask.png';Image.fromarray(full).save(path)
    labels=np.where(full[:,:,0]>32,64,np.where(full[:,:,2]>32,255,np.where(full[:,:,1]>32,128,0))).astype(np.uint8);counts={str(v):int((labels==v).sum()) for v in [0,64,128,255]}
    assert all(counts[str(v)]>100 for v in [64,128,255]);outside=int((np.any(full>0,axis=2)&(sup<=32)).sum());assert outside==0
    th=512;tw=round(896*512/1200);imp=np.zeros((th,tw),np.uint8)
    for y in range(th):
        sy0=y*1200//th;sy1=max(sy0+1,(y+1)*1200//th)
        for x in range(tw):
            sx0=x*896//tw;sx1=max(sx0+1,(x+1)*896//tw);b=labels[sy0:sy1,sx0:sx1];h=int((b==64).sum());bo=int((b==128).sum());ha=int((b==255).sum())
            imp[y,x]=0 if h+bo+ha==0 else 255 if ha>=h and ha>=bo else 64 if h>=bo else 128
    survive={str(v):int((imp==v).sum()) for v in [64,128,255]};assert all(survive[k]>20 for k in survive)
    base=rgb[:,:810].astype(float);a=A.astype(float)/255;comp=np.clip(base*a[:,:,None]+np.array([185,154,120])*(1-a[:,:,None]),0,255).astype(np.uint8)
    comp12=cv2.resize(comp,(896,1200),interpolation=cv2.INTER_LANCZOS4);ov=comp12.copy();sel=np.any(full>0,axis=2);ov[sel]=(comp12[sel]*.55+full[sel]*.45).astype(np.uint8)
    Image.fromarray(ov).save(O/f'{sid}_mask896_on_real_idle.png');thumbs.append(cv2.resize(ov,(336,450)))
    man.append({'skin':sid,'path':str(path),'size':[896,1200],'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'idle':str(idle),'idle_sha256':hashlib.sha256(idle.read_bytes()).hexdigest(),
      'affine':'identity (idle copied, not re-normalized); 810x1080 -> 896x1200 nearest','zones_810x1080':{k:z[k] for k in ['head','body','hands']},'zone_pixel_counts':counts,'outside_idle_alpha_nonzero':outside,'r8_import_survive':survive,'overlay':str(O/f'{sid}_mask896_on_real_idle.png')})
Image.fromarray(np.concatenate(thumbs,1)).save(O/'all6_mask_on_real_idle.jpg',quality=90)
(R/'mask_final_validation.json').write_text(json.dumps(man,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps([{k:x[k] for k in ['skin','zone_pixel_counts','r8_import_survive']} for x in man]))
