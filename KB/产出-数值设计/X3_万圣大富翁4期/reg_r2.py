import io,os,uuid,re,subprocess,shutil
CL='C:/x3p-wt-hwvoy-cl/client/Assets/'
R2='C:/ADHD_agent/KB/产出-本地化与美术/X3/万圣大富翁4期纪念卡_20261009/第二轮_20261010/'
U=CL+'Resources/MemorialCardUpgrade/'
pick={93:('Nightrose','nightrose','P1_夜玫瑰/p1','face1_c2',None,'memory1_c1','memory2_c1'),
      94:('Hani','hani','P2_哈妮/p2','face1_c1',None,'memory1_c1','memory2_c2'),
      96:('Adina','adina','P4_阿迪娜/p4','face1_c1','face2_c2','memory1_c2','memory2_c1')}
allg=subprocess.run(['git','-C','C:/x3-project','grep','-h','-o','^guid: [0-9a-f]*','origin/dev_festival','--','client/Assets/Resources','client/Assets/Res'],capture_output=True,text=True).stdout
used=set(x.split()[-1] for x in allg.split('\n') if x)
def ng():
    while True:
        g=uuid.uuid4().hex
        if g not in used: used.add(g); return g
tmpl=io.open(U+'Tiamat/tiamat_t2_memory_1.png.meta',encoding='utf-8').read()
disp=[];pk=[];pv=[]
for cid,(fo,pre,src,f1,f2,m1,m2) in pick.items():
    shutil.copyfile(R2+f'{src}_{f1}_680x1024.png', U+f'{fo}/{pre}_t2_face1.png')
    if f2: shutil.copyfile(R2+f'{src}_{f2}_680x1024.png', U+f'{fo}/{pre}_t2_face2.png')
    shutil.copyfile(R2+os.path.dirname(src)+f'/icon_card_image_{cid}.png', CL+f'Res/UI/Spirits/ItemIcons/icon_card_image_{cid}.png')
    for n,m in ((1,m1),(2,m2)):
        fn=f'{pre}_t2_memory_{n}.png'; dst=U+f'{fo}/{fn}'; assert not os.path.exists(dst)
        shutil.copyfile(R2+f'{src}_{m}_576x1024.png',dst)
        g=ng(); mm=re.sub(r'^guid: [0-9a-f]+','guid: '+g,tmpl,count=1,flags=re.M)
        mm=re.sub(r'spriteID: [0-9a-f]+','spriteID: '+uuid.uuid4().hex,mm)
        io.open(dst+'.meta','w',encoding='utf-8',newline='\n').write(mm)
        k=f'img_memorial_card_{cid}_memory{n}'
        disp.append(f'  - key: {k}\n    type: Memory\n    desc: Memorial card {cid} memory{n} ({fo} halloween)\n    guid: {g}\n    exportCode: 0\n')
        pk.append(f'    - DK_{k}\n'); pv.append(f'    - key: DK_{k}\n      objPath: Assets/Resources/MemorialCardUpgrade/{fo}/{fn}\n')
p=CL+'Editor/Config/DisplayKey/Display_Memory.asset'; s=io.open(p,encoding='utf-8',newline='').read()
a='  - key: img_memorial_card_96_face2\n'; i=s.index(a); j=s.index('  - key:',i+len(a)); s=s[:j]+''.join(disp)+s[j:]
io.open(p,'w',encoding='utf-8',newline='').write(s)
p=CL+'Res/Config/DisplayKey/Path_Memory.asset'; s=io.open(p,encoding='utf-8',newline='').read()
a='    - DK_img_memorial_card_96_face2\n'; assert s.count(a)==1; i=s.index(a)+len(a); s=s[:i]+''.join(pk)+s[i:]
b='    - key: DK_img_memorial_card_96_face2\n'; i=s.index(b)+len(b); i=s.index('\n',i)+1; s=s[:i]+''.join(pv)+s[i:]
io.open(p,'w',encoding='utf-8',newline='').write(s)
ks=re.findall(r'^    - (DK_\S+)$',s,re.M); vs=re.findall(r'^    - key: (DK_\S+)$',s,re.M); print('aligned',ks==vs,len(ks))
