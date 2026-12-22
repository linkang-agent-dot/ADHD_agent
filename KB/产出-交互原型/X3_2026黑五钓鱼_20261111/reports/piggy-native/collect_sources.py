from pathlib import Path
import json,subprocess,re
P=Path(__file__).parents[2];R=Path(__file__).parent;d=json.loads((P/'reports/web-runtime-audit/audit-evidence.json').read_text(encoding='utf-8'));print(type(d).__name__,list(d));print('sources type',type(d.get('sources')).__name__)
if isinstance(d.get('sources'),dict):
 for k,v in d['sources'].items():
  if any(s in k for s in ['OrderRule','FishingGameCfg','Piggy','Pack__Pack']):print(k,str(v)[:1200])
sha='f6c7136e730eebc837eb6152f41d4e798a064cd2'
for path in ['client/Assets/Res/UI/Prefab/FishingGame/Dependencies/UiFishingPiggyBank.prefab','client/Assets/Scripts/UI/Actv/FishingGame/UIFishPiggyBank.cs']:
 raw=subprocess.check_output(['git','-C','C:/x3-project','show',sha+':'+path]);(R/('native-'+Path(path).stem+'.txt')).write_bytes(raw);print('saved',path,len(raw))
for root in ['C:/ADHD_agent/KB','D:/KB_录屏过程稿','E:/X3FishingIncr_20261110']:
 if not Path(root).exists():continue
 p=subprocess.run(['rg','--files','-g','*piggy*','-g','*Piggy*','-g','*存钱*','-g','*储蓄*',root],capture_output=True);assert p.returncode in [0,1];lines=p.stdout.decode('utf-8').splitlines();(R/(root[0]+'-candidate-files.json')).write_text(json.dumps(lines,ensure_ascii=False,indent=2),encoding='utf-8');print(root,len(lines));print('\n'.join(lines[:18]))
