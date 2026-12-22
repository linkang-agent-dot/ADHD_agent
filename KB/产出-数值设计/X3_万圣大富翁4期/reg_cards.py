import io,os,uuid,re,subprocess
from PIL import Image
CL='C:/x3p-wt-hwvoy-cl/client/Assets/'
SRC='C:/ADHD_agent/KB/产出-本地化与美术/X3/万圣大富翁4期纪念卡_20261009/'
CARDS=[(93,'Nightrose','nightrose','P1_夜玫瑰/p1_face1_c1','P1_夜玫瑰/p1_face2_c2','Nightrose halloween'),
       (94,'Hani','hani','P2_哈妮/p2_face1_c1','P2_哈妮/p2_face2_c2','Hani halloween witch'),
       (96,'Adina','adina','P4_阿迪娜/p4_face1_c1','P4_阿迪娜/p4_face2_c2','Adina halloween eclipse hunter')]
allguids=subprocess.run(['git','-C','C:/x3-project','grep','-h','-o','^guid: [0-9a-f]*','origin/dev_festival','--','client/Assets/Resources','client/Assets/Res'],capture_output=True,text=True).stdout
used=set(x.split()[-1] for x in allguids.split('\n') if x)
def ng():
    while True:
        g=uuid.uuid4().hex
        if g not in used: used.add(g); return g
tmpl=io.open(CL+'Resources/MemorialCardUpgrade/Marina/marina_t2_face1.png.meta',encoding='utf-8').read()
ftmpl=io.open(CL+'Resources/MemorialCardUpgrade/Marina.meta',encoding='utf-8').read()
disp_add=[]; path_keys=[]; path_vals=[]
for cid,folder,pre,f1,f2,desc in CARDS:
    d=CL+'Resources/MemorialCardUpgrade/'+folder
    assert not os.path.exists(d),d
    os.makedirs(d)
    io.open(d+'.meta','w',encoding='utf-8',newline='\n').write(re.sub(r'guid: [0-9a-f]+','guid: '+ng(),ftmpl,1))
    for face,src in (('face1',f1),('face2',f2)):
        fn=f'{pre}_t2_{face}.png'
        Image.open(SRC+src+'_1360x2048.png').convert('RGB').resize((680,1024),Image.LANCZOS).save(d+'/'+fn)
        g=ng()
        m=re.sub(r'^guid: [0-9a-f]+','guid: '+g,tmpl,count=1,flags=re.M)
        m=re.sub(r'spriteID: [0-9a-f]+','spriteID: '+uuid.uuid4().hex,m)
        io.open(d+'/'+fn+'.meta','w',encoding='utf-8',newline='\n').write(m)
        k=f'img_memorial_card_{cid}_{face}'
        disp_add.append(f'  - key: {k}\n    type: Memory\n    desc: Memorial card {cid} {face} ({desc})\n    guid: {g}\n    exportCode: 0\n')
        path_keys.append(f'    - DK_{k}\n')
        path_vals.append(f'    - key: DK_{k}\n      objPath: Assets/Resources/MemorialCardUpgrade/{folder}/{fn}\n')
# Display: insert after the 92_memory2 block (or 92_face2 block end)
p=CL+'Editor/Config/DisplayKey/Display_Memory.asset'; s=io.open(p,encoding='utf-8',newline='').read()
anchor='  - key: img_memorial_card_92_face2\n'; i=s.index(anchor); j=s.index('  - key:',i+len(anchor))
s=s[:j]+''.join(disp_add)+s[j:]; io.open(p,'w',encoding='utf-8',newline='').write(s)
p=CL+'Res/Config/DisplayKey/Path_Memory.asset'; s=io.open(p,encoding='utf-8',newline='').read()
a='    - DK_img_memorial_card_92_memory2\n'; assert s.count(a)==1; i=s.index(a)+len(a); s=s[:i]+''.join(path_keys)+s[i:]
b='    - key: DK_img_memorial_card_92_memory2\n'; i=s.index(b)+len(b); i=s.index('\n',i)+1; assert s[s.rfind('\n',0,i-1)+1:i].strip().startswith('objPath')
s=s[:i]+''.join(path_vals)+s[i:]; io.open(p,'w',encoding='utf-8',newline='').write(s)
print('ok',len(disp_add))
