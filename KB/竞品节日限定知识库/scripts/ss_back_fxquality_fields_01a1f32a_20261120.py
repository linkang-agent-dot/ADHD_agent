"""Inspect original serialized FXQuality fields; no component substitution."""
import json,sys
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')
import UnityPy
D=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a'
audit=json.loads((D/'后半原prefab动态审计.json').read_text(encoding='utf-8-sig'))
ids=['29200920','29200921','29201317','29201373','29201456','29201544','29201549']
records=[]
for row in audit['records']:
 if row['id'] not in ids:continue
 env=UnityPy.load(row['source_path'])
 for script in row['original_attached_scripts']:
  if script['class']!='FXQualityPlayer':continue
  obj=next(o for o in env.objects if o.path_id==int(script['path_id']))
  tree=obj.read_typetree()
  records.append(dict(id=row['id'],script=script,tree=tree))
out=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120/原脚本证据/FXQuality7原字段.json')
out.write_text(json.dumps(dict(records=records,source_mutated=False),ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(records,ensure_ascii=False)[:12000])
