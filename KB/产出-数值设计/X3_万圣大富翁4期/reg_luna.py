import io,os,uuid,re,subprocess,shutil
CL='C:/x3p-wt-hwvoy-cl/client/Assets/'
R='C:/ADHD_agent/KB/产出-本地化与美术/X3/万圣大富翁4期纪念卡_20261009/第四轮_露娜_20261010/'
U=CL+'Resources/MemorialCardUpgrade/'
allg=subprocess.run(['git','-C','C:/x3-project','grep','-h','-o','^guid: [0-9a-f]*','origin/dev_festival','--','client/Assets/Resources','client/Assets/Res'],capture_output=True,text=True).stdout
used=set(x.split()[-1] for x in allg.split('\n') if x)
def ng():
    while True:
        g=uuid.uuid4().hex
        if g not in used: used.add(g); return g
tmpl=io.open(U+'Tiamat/tiamat_t2_memory_1.png.meta',encoding='utf-8').read()
ftmpl=io.open(U+'Marina.meta',encoding='utf-8').read()
d=U+'Luna'; assert not os.path.exists(d); os.makedirs(d)
io.open(d+'.meta','w',encoding='utf-8',newline='\n').write(re.sub(r'guid: [0-9a-f]+','guid: '+ng(),ftmpl,count=1))
files=[('face1','face1/luna_face1_c1_680x1024.png','luna_t2_face1.png'),('face2','face2/luna_face2_c1_fixgem_680x1024.png','luna_t2_face2.png'),
       ('memory1','memory/luna_memory1_c1_576x1024.png','luna_t2_memory_1.png'),('memory2','memory/luna_memory2_c1_576x1024.png','luna_t2_memory_2.png')]
disp=[];pk=[];pv=[]
for k,src,fn in files:
    shutil.copyfile(R+src,d+'/'+fn); g=ng()
    mm=re.sub(r'^guid: [0-9a-f]+','guid: '+g,tmpl,count=1,flags=re.M); mm=re.sub(r'spriteID: [0-9a-f]+','spriteID: '+uuid.uuid4().hex,mm)
    io.open(d+'/'+fn+'.meta','w',encoding='utf-8',newline='\n').write(mm)
    key=f'img_memorial_card_95_{k}'
    disp.append(f'  - key: {key}\n    type: Memory\n    desc: Memorial card 95 {k} (Luna halloween catrina)\n    guid: {g}\n    exportCode: 0\n')
    pk.append(f'    - DK_{key}\n'); pv.append(f'    - key: DK_{key}\n      objPath: Assets/Resources/MemorialCardUpgrade/Luna/{fn}\n')
p=CL+'Editor/Config/DisplayKey/Display_Memory.asset'; s=io.open(p,encoding='utf-8',newline='').read()
a='  - key: img_memorial_card_96_memory2\n'; i=s.index(a); j=s.index('  - key:',i+len(a)); s=s[:j]+''.join(disp)+s[j:]
io.open(p,'w',encoding='utf-8',newline='').write(s)
p=CL+'Res/Config/DisplayKey/Path_Memory.asset'; s=io.open(p,encoding='utf-8',newline='').read()
a='    - DK_img_memorial_card_96_memory2\n'; assert s.count(a)==1; i=s.index(a)+len(a); s=s[:i]+''.join(pk)+s[i:]
b='    - key: DK_img_memorial_card_96_memory2\n'; i=s.index(b)+len(b); i=s.index('\n',i)+1; s=s[:i]+''.join(pv)+s[i:]
io.open(p,'w',encoding='utf-8',newline='').write(s)
ks=re.findall(r'^    - (DK_\S+)$',s,re.M); vs=re.findall(r'^    - key: (DK_\S+)$',s,re.M); print('aligned',ks==vs)
# P3 背景：同名覆盖
from PIL import Image
bg=CL+'Res/UI/Spirits/ActvVoyage/img_Activity_voyage_halloween_bg_luna.png'
im=Image.open(R+'棋盘背景/img_Activity_voyage_halloween_bg_luna_亡灵节_c2_540x960.png'); assert im.size==Image.open(bg).size; shutil.copyfile(R+'棋盘背景/img_Activity_voyage_halloween_bg_luna_亡灵节_c2_540x960.png',bg)
print('bg replaced')
