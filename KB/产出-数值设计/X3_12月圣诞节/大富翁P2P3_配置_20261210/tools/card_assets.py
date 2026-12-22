# 落图 + meta + Display/Path 双写 + 图集 P9 packables；只追加，不改别人行
import os,sys,uuid,subprocess,shutil,re
from PIL import Image
WT='D:/X3Worktrees/xmas-monopoly-p2p3-20261210'; CL=WT+'/client/Assets'
KB='C:/ADHD_agent/KB/产出-本地化与美术/X3/圣诞大富翁P2P3纪念卡_20261210'
APPLY='--apply' in sys.argv
def gshow(p): return subprocess.run(['git','-C',WT,'show','origin/dev_festival:'+p],capture_output=True).stdout.decode('utf-8')
T_PNG=gshow('client/Assets/Res/UI/Spirits/MemorialCardUpgrade/Samira/samira_t4_face1.png.meta')
T_MP4=gshow('client/Assets/Res/Video/Memory/samira_t4_face1_dynamic.mp4.meta')
T_ICON=gshow('client/Assets/Res/UI/Spirits/ItemIcons/New/icon_card_image_xmas_bella.png.meta')
T_DIR=gshow('client/Assets/Res/UI/Spirits/MemorialCardUpgrade/Bella.meta')
for t in (T_PNG,T_MP4,T_ICON,T_DIR): assert t.startswith('fileFormatVersion')
CARDS=[('1088','P2_弗莱彻','fletcher','Fletcher','Fletcher Christmas'),('1089','P3_克利欧佩特拉','cleopatra','Cleopatra','Cleopatra Christmas')]
def newmeta(tpl):
    g=uuid.uuid4().hex; s=tpl.replace(re.search(r'^guid: (\w+)',tpl,re.M).group(1),g)
    m=re.search(r'spriteID: (\w+)',tpl)
    if m: s=s.replace(m.group(1),uuid.uuid4().hex)
    return g,s
plan=[]  # (src,dst,tpl,ns,dk,objPath,desc,spec)
for cid,kbdir,low,Dir,who in CARDS:
    F=f'{KB}/{kbdir}/FINAL'; mu=f'Assets/Res/UI/Spirits/MemorialCardUpgrade/{Dir}'
    for n,k,d,sz in [('t4_face1','face1','face1',(680,1024)),('t4_face2','face2','face2',(680,1024)),('t4_memory_1','memory1','memory1',(576,1024)),('t4_memory_2','memory2','memory2',(576,1024))]:
        plan.append((f'{F}/{low}_{n}.png',f'{mu}/{low}_{n}.png',T_PNG,'Memory',f'img_memorial_card_{cid}_{k}',f'Memorial card {cid} {d} ({who})',sz))
    for f in ('face1','face2'):
        plan.append((f'{F}/{low}_t4_{f}_dynamic.mp4',f'Assets/Res/Video/Memory/{low}_t4_{f}_dynamic.mp4',T_MP4,'Video',f'video_memorial_card_{cid}_{f}',f'Memorial card {cid} dynamic {f} ({who} loop)',None))
    tag='P2' if cid=='1088' else 'P3'
    plan.append((f'{F}/icon_card_image_{tag}.png',f'Assets/Res/UI/Spirits/ItemIcons/New/icon_card_image_xmas_{low}.png',T_ICON,'Item',f'icon_card_image_xmas_{low}',f'Memorial card {cid} {who} item icon',(256,256)))
# 规格
for src,dst,tpl,ns,dk,desc,sz in plan:
    assert os.path.isfile(src),src
    if sz:
        im=Image.open(src); assert im.size==sz,(src,im.size)
        if ns=='Item': assert im.mode=='RGBA' and im.getextrema()[3][0]<255,(src,im.mode)
    assert not os.path.exists(CL[:-6]+'/'+dst),('exists',dst)
print('spec ok',len(plan))
if not APPLY: sys.exit()
newd=CL+'/Res/UI/Spirits/MemorialCardUpgrade/Fletcher'
if not os.path.exists(newd+'.meta'):
    os.makedirs(newd,exist_ok=True); open(newd+'.meta','w',newline='\n').write(newmeta(T_DIR)[1])
add={'Memory':[],'Video':[],'Item':[]}; icon_guids=[]
for src,dst,tpl,ns,dk,desc,sz in plan:
    p=CL[:-6]+'/'+dst; os.makedirs(os.path.dirname(p),exist_ok=True); shutil.copyfile(src,p)
    g,m=newmeta(tpl); open(p+'.meta','w',newline='\n').write(m)
    add[ns].append((dk,desc,g,dst)); 
    if ns=='Item': icon_guids.append(g)
for ns,items in add.items():
    dp=f'{CL}/Editor/Config/DisplayKey/Display_{ns}.asset'; s=open(dp,encoding='utf-8',newline='').read()
    assert s.endswith('\n') and '\r\n' not in s
    for dk,desc,g,dst in items:
        assert f'  - key: {dk}\n' not in s
        s+=f'  - key: {dk}\n    type: {ns}\n    desc: {desc}\n    guid: {g}\n    exportCode: 0\n'
    open(dp,'w',encoding='utf-8',newline='').write(s)
    pp=f'{CL}/Res/Config/DisplayKey/Path_{ns}.asset'; s=open(pp,encoding='utf-8',newline='').read()
    i=s.index('\n    values:\n')
    keys=''.join(f'    - DK_{dk}\n' for dk,*_ in items); vals=''.join(f'    - key: DK_{dk}\n      objPath: {dst}\n' for dk,desc,g,dst in items)
    for dk,*_ in items: assert f'DK_{dk}\n' not in s
    s=s[:i+1]+keys+s[i+1:]; assert s.endswith('\n'); s+=vals
    open(pp,'w',encoding='utf-8',newline='').write(s)
at=f'{CL}/Res/UI/Spirits/ItemIcons/AtlasItmeIcons_P9.spriteatlas'; s=open(at,encoding='utf-8',newline='').read()
anchor='    - {fileID: 21300000, guid: 5b60293979e04f42ac2fbaf14db455f0, type: 3}\n    bindAsDefault: 0\n'
assert s.count(anchor)==1
s=s.replace(anchor,anchor.split('\n')[0]+'\n'+''.join(f'    - {{fileID: 21300000, guid: {g}, type: 3}}\n' for g in icon_guids)+'    bindAsDefault: 0\n')
open(at,'w',encoding='utf-8',newline='').write(s)
for ns,items in add.items():
    for dk,desc,g,dst in items: print(ns,'DK_'+dk,g,dst)
