from pathlib import Path
import shutil
p=Path('df_scan.py');s=p.read_text(encoding='utf-8-sig')
s=s.replace("or 'HealingJourney' in f","or f in journey").replace("videos=[]","journey=set(re.findall('\"(Assets/Res/Video/[^\\\"]+)\"',src[BASE+'AssetBundleCollect.HealingJourney.cs'].split('string[] HealingJourneyVideoFolders')[1].split('};')[0]))\n videos=[]")
s=s.replace("if p in layout:return 1,'按需清单'", """if p in layout:return 1,'按需清单'
  if p.lower().endswith(('.png','.jpg','.jpeg','.tga')) and (p.startswith(tuple('Assets/Res/UI/Spirits/'+x for x in ['Role/SeaVow/','Role/SeaVowEnvelope/','Role/HeroClubBg/','Personalise/AvatarFrame/Img_Player_AvatarFrame_seavow_'])) or ('_Skin' in p and p.startswith(('Assets/Res/UI/Spirits/Role/Character Portraits/','Assets/Res/UI/Spirits/Role/HeroCard/'))) or (p.startswith('Assets/Res/UI/Spirits/Club/images/mask/') and p.endswith('90_mask.png'))):return 1,'原生布局自动按需'""")
s=s.replace("stats=dict(sha=ref","stats=dict(registered=sorted(split),unmatched=sorted(split-set(folders)),sha=ref")
s=s.replace("for p in sorted(seen):","for p in sorted(seen):")
s=s.replace("stats=dict(registered","table('视频直引',['目标','预制体','行号','来源按需','基线内','大小MiB'],([q,p,i,m,int(q in allowed),round(sizes[q]/1048576,3)] for q in sorted(refs) if q in sizes for p,i,m in refs[q]))\n stats=dict(registered")
p.write_text(s,encoding='utf8')
p=Path('objects.py');s=p.read_text(encoding='utf-8-sig')
s=s[:s.index(" for i in range(0,len(files),300):")]+""" import tempfile
 with tempfile.TemporaryFile() as inp:
  inp.write(''.join(k+'\\\\n' for k in files.values()).encode());inp.seek(0)
  with sp.Popen(['git','--git-dir',str(G),'cat-file','--batch'],stdin=inp,stdout=sp.PIPE,stderr=sp.DEVNULL,creationflags=sp.CREATE_NO_WINDOW,env=dict(os.environ,GIT_NO_LAZY_FETCH='1')) as proc:
   buf=proc.stdout
   for p,k in files.items():
    line=buf.readline().split()
    if len(line)!=3 or line[0].decode()!=k:raise RuntimeError('missing '+p)
    b=buf.read(int(line[2]));buf.read(1)
    yield p,b
   if proc.wait():raise RuntimeError('cat-file failed')
"""
p.write_text(s,encoding='utf8')

