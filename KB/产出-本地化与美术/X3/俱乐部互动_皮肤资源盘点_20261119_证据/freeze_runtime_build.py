"""Freeze club runtime/build rules and validator whitelist, including source equivalence."""
import sys,json,subprocess,re,fnmatch
from pathlib import Path
ROOT=Path(__file__).parent;sys.path.insert(0,r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\钓鱼资源到位扫描_20261119_证据');from snapshot import Snapshot,PINS,REPO
PINS['df']='cbd7ba2d50adb6aafcdc7830934383e3f6c528c9';ps=['client/Assets/Scripts/UI/Club/UIHeroClub.Interact.cs','client/Assets/Scripts/UI/Club/UIHeroClub.InteractLayer.cs','client/Assets/Scripts/UI/Club/UIHeroClub.Qte.cs','client/Assets/Scripts/UI/Club/HeroClubQteLoader.cs','client/ProjectSettings/TFW Settings/Editor/BuildConfigValidatorSettings.asset'];out={}
for b in ['df','audit']:
 s=Snapshot(b);rows={}
 for p in ps:
  raw=subprocess.check_output(['git','-C',str(REPO),'show',s.sha+':'+p]);dst=ROOT/'source'/b/p;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(raw);rows[p]={'blob':subprocess.check_output(['git','-C',str(REPO),'rev-parse',s.sha+':'+p]).decode().strip()}
 white=subprocess.check_output(['git','-C',str(REPO),'show',s.sha+':'+ps[-1]]).decode();patterns=re.findall(r'^  - (Assets/[^\n]+)',white,re.M);qtefiles=[p for p in s.tree if p.startswith('client/Assets/Res/Audio/HeroClubQte/') and p.endswith(('.json','.ogg'))];missing=[p for p in qtefiles if not any(fnmatch.fnmatchcase(p.removeprefix('client/'),x.strip()) for x in patterns)];out[b]={'sha':s.sha,'sources':rows,'qte_validator_files':len(qtefiles),'qte_whitelist_missing':missing,'patterns':patterns};print(b,'qteFiles',len(qtefiles),'whitelistMissing',missing);s.close()
out['equivalent']={p:out['df']['sources'][p]['blob']==out['audit']['sources'][p]['blob'] for p in ps};print('equivalence',out['equivalent']);(ROOT/'runtime_build_evidence.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
