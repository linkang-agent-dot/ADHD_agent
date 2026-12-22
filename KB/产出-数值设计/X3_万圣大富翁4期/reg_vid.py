import io,os,uuid,re,subprocess,shutil
CL='C:/x3p-wt-hwvoy-cl/client/Assets/'
D='C:/ADHD_agent/KB/产出-本地化与美术/X3/万圣大富翁4期纪念卡_20261009/第三轮_动态卡面_20261010/'
V=CL+'Res/Video/Memory/'
cards=[(93,'Nightrose','nightrose'),(94,'Hani','hani'),(96,'Adina','adina')]
allg=subprocess.run(['git','-C','C:/x3-project','grep','-h','-o','^guid: [0-9a-f]*','origin/dev_festival','--','client/Assets/Res','client/Assets/Resources'],capture_output=True,text=True).stdout
used=set(x.split()[-1] for x in allg.split('\n') if x)
def ng():
    while True:
        g=uuid.uuid4().hex
        if g not in used: used.add(g); return g
tmpl=io.open(V+'tiamat_t2_face1_dynamic.mp4.meta',encoding='utf-8').read()
disp=[];pk=[];pv=[]
for cid,fo,pre in cards:
    for n in (1,2):
        fn=f'{pre}_t2_face{n}_dynamic.mp4'; dst=V+fn; assert not os.path.exists(dst)
        shutil.copyfile(D+f'{fo}/{fn}',dst); g=ng()
        io.open(dst+'.meta','w',encoding='utf-8',newline='\n').write(re.sub(r'^guid: [0-9a-f]+','guid: '+g,tmpl,count=1,flags=re.M))
        k=f'video_memorial_card_{cid}_face{n}'
        disp.append(f'  - key: {k}\n    type: Video\n    desc: Memorial card {cid} face{n} dynamic ({fo} halloween)\n    guid: {g}\n    exportCode: 0\n')
        pk.append(f'    - DK_{k}\n'); pv.append(f'    - key: DK_{k}\n      objPath: Assets/Res/Video/Memory/{fn}\n')
p=CL+'Editor/Config/DisplayKey/Display_Video.asset'; s=io.open(p,encoding='utf-8',newline='').read()
a='  - key: video_memorial_card_92_face2\n'; i=s.index(a); j=s.find('  - key:',i+len(a)); j=len(s) if j<0 else j
s=s[:j]+''.join(disp)+s[j:]; io.open(p,'w',encoding='utf-8',newline='').write(s)
p=CL+'Res/Config/DisplayKey/Path_Video.asset'; s=io.open(p,encoding='utf-8',newline='').read()
a='    - DK_video_memorial_card_92_face2\n'; assert s.count(a)==1; i=s.index(a)+len(a); s=s[:i]+''.join(pk)+s[i:]
b='    - key: DK_video_memorial_card_92_face2\n'; i=s.index(b)+len(b); i=s.index('\n',i)+1; s=s[:i]+''.join(pv)+s[i:]
io.open(p,'w',encoding='utf-8',newline='').write(s)
ks=re.findall(r'^    - (DK_\S+)$',s,re.M); vs=re.findall(r'^    - key: (DK_\S+)$',s,re.M); print('aligned',ks==vs,len(ks))
