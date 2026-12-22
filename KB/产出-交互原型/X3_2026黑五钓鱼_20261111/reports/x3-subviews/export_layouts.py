from pathlib import Path
from prefab_tools import parse,geometry,scan_meta_guids
import json,re,subprocess,hashlib
R=Path(__file__).parent;idx=json.loads((R/'source-index.json').read_text(encoding='utf-8'));out={};wanted=set()
for name,source in idx['sources'].items():
 if not source['path'].endswith('.prefab'):continue
 snapshot=parse(Path(source['snapshot']).read_text(encoding='utf-8-sig'));geo=geometry(snapshot);rows=[]
 for t,n in snapshot['nodes'].items():
  r=n['rect'];row={k:n[k]for k in ['id','path','line','active','parent','components']};row['rect']={k:r[k]for k in ['m_LocalScale','m_AnchorMin','m_AnchorMax','m_AnchoredPosition','m_SizeDelta','m_Pivot']if k in r};row['geometry']=geo[t];rows.append(row)
  for c in n['components']:
   if c.get('m_Sprite',{}).get('guid'):wanted.add(c['m_Sprite']['guid'])
 for ins in snapshot['instances']:
  if ins['data'].get('m_SourcePrefab',{}).get('guid'):wanted.add(ins['data']['m_SourcePrefab']['guid'])
 out[name]={'source':source['path'],'nodes':rows,'instances':snapshot['instances']};print(name,len(rows),'nodes',len(snapshot['instances']),'nested prefabs',flush=True)
cache=json.loads((R.parent/'piggy-native/guid-map.json').read_text(encoding='utf-8'));mapping=scan_meta_guids(wanted,Path('C:/x3-project/client/Assets/Res/UI'),cache);(R/'guid-map.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=2),encoding='utf-8');(R/'layouts.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');missing=sorted(wanted-set(mapping));(R/'unresolved-guids.json').write_text(json.dumps(missing,indent=2),encoding='utf-8');print('Snapshots',len(out),'resolved',len(wanted)-len(missing),'/',len(wanted),'missing',len(missing))
