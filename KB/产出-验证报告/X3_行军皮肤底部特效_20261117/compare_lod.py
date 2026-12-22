from pathlib import Path
import json,re,sys
sys.stdout.reconfigure(encoding='utf-8');r=Path(__file__).parent;p2=Path('E:/P2/client/client/Assets/P2/Res/Map/CityBuildingNew/JuneSkin2025');out=[]
ids={'1664920181237732525':'water_a','2869808208404251385':'water_a (1)','5844492784595895039':'shuipo'}
paths=[p2/lod/(model+'.prefab')for lod in ['Low','High']for model in ['JuneSkin2025Lv1','JuneSkin2025Lv2','JuneSkin2025LvALL']]
paths += [Path('C:/x3-project/client/Assets/Res/Unit/WorldMap/Ship/JuneSuit2025/Prefab')/(name+'.prefab')for name in ['JuneSuit2025L1','JuneSuit2025L2','JuneSuit2025All']]
for p in paths:
 s=p.read_text(encoding='utf-8');mods=[]
 for m in re.finditer(r'- target: \{fileID: (\d+), guid: ([a-f0-9]+),\s*type: \d+\}\s*propertyPath: m_IsActive\s*value: ([^\n]*)',s):
  if m[1]in ids:mods.append({'name':ids[m[1]],'id':m[1],'guid':m[2],'value':m[3]})
 out.append({'path':str(p),'water_overrides':mods})
(r/'lod-comparison.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(out,ensure_ascii=False,indent=2))
