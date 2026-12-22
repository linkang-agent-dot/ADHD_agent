from pathlib import Path
import subprocess,yaml,json
P=Path(__file__).parent;R=r'C:\x3-project'
def get(path):return subprocess.check_output(['git','-C',R,'show','origin/dev_festival:'+path]).decode('utf-8-sig')
raw=get('client/Assets/TFWConfig/BuildConfig/BundleConfig.asset');data=yaml.safe_load('\n'.join(raw.splitlines()[3:]))['MonoBehaviour']
print('KEYS',list(data))
for name,items in data.items():
 if not isinstance(items,list):continue
 print('SECTION',name,len(items))
 matches=[x for x in items if isinstance(x,dict) and any(k in str(x) for k in ['FishingGame','FishingPiggy','x3.uisprite','x3.ui_sprite'])]
 print('MATCHES',json.dumps(matches[:5],ensure_ascii=False))
(P/'buildconfig_shape.json').write_text(json.dumps({'keys':list(data),'matching':{k:[x for x in v if isinstance(x,dict) and any(t in str(x) for t in ['FishingHarbor','FishingPiggy','x3.uisprite','x3.ui_sprite'])] for k,v in data.items() if isinstance(v,list)}},ensure_ascii=False,indent=2),encoding='utf-8')
