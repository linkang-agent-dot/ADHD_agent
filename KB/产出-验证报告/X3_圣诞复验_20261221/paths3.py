from resources import *
import hashlib
native='client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/NativeUiOnDemand.txt'
images=[p for p in assets if '101711_interact_' in p and p.endswith('.png')]
for t,r,tip in zip(targets,refs,['e0fef9711fb','55a16f6f222']):
 w=wt(t)
 vs=[p for p in assets+Path('scope.txt').read_text().splitlines() if p.endswith('.mp4')]
 videos=blobs(tip,vs)
 assert len(videos)==24
 for p,v in videos.items():
  assert re.search(r'^client/Assets/Res/Video/Hero/(Club/(\d{4})/(\d{6})/RoleF\2_\3_\w+_sbs|Skin/\d{4}/\w+_sbs|Interact/1017/101711/\w+)\.mp4$',p),p
  assert hashlib.sha256((w/p).read_bytes()).hexdigest().encode() in v,p
 raw=git('show',r+':client/Tools/DLC/sync_raw_dirs.txt').decode().splitlines()
 assert all(x in raw for x in ['Assets/Res/Video/Hero','Assets/Res/Video/MonsterMonopoly'])
 q=blobs(tip,[p+'.meta' for p in images])
 gs=[re.search(rb'^guid: (\w+)',d,re.M)[1].decode() for d in q.values()]
 assert len(gs)==3 and all((w/native).read_text().splitlines().count(p[7:])==1 for p in images)
 out=s.run(['git','-C',R,'grep','--threads=3','-l','-E','|'.join(gs),tip,'--',*['client/Assets/**/*.'+e for e in ['prefab','asset','mat','unity','controller','anim','spriteatlas']]],capture_output=True)
 assert out.returncode in [0,1]
 print(t,'mp4 24 ok, raw ok, UI direct hits',out.stdout.decode()[:320],flush=True)
