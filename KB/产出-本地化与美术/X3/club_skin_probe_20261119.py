import sys,json,re,collections
from pathlib import Path
ROOT=Path(r'C:\ADHD_agent\KB\产出-本地化与美术\X3\俱乐部互动_皮肤资源盘点_20261119_证据');sys.path.insert(0,r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\钓鱼资源到位扫描_20261119_证据');from snapshot import Snapshot,PINS
PINS['df']='cbd7ba2d50adb6aafcdc7830934383e3f6c528c9';j=json.loads((ROOT/'intake.json').read_text(encoding='utf-8'));s=Snapshot('df');skins=j['df']['skins'];print('BASE',sum(r['ID']==r['Group'] for r in skins),'quality',collections.Counter(r.get('CollectTxt','未标') for r in skins));print('SPECIAL',[ (r['ID'],r['Name'],r.get('CollectTxt'),r.get('备注')) for r in skins[-24:]])
ps=[p for p in s.tree if p.startswith('client/Assets/Scripts/UI/Club/') and p.endswith('.cs') and any(x in p.rsplit('/',1)[-1] for x in ['UIHeroClub','HeroClubQteLoader','HeroClubQteAudio','HeroClubQteTimeline'])]
for p in ps:
 dst=ROOT/'source'/'df'/p;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(s.get(p))
files=[p for p in s.tree if p.startswith('client/Assets/Res/Video/HeroClubVideo/') and p.endswith(('.mp4','.json'))];qtes=[p for p in s.tree if p.startswith('client/Assets/Res/Audio/HeroClubQte/') and p.endswith('.json')];(ROOT/'club_media_files_df.json').write_text(json.dumps({'videos':files,'timelines':qtes},ensure_ascii=False,indent=2),encoding='utf-8');print('videos',len(files),'QTE',qtes);print('examples',files[:7]);s.close()
