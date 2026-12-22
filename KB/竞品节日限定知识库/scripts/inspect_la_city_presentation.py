import json
from collect_eight_game_assets import CACHE,ROOT
r=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records']
for x in r:
 if x.get('project')=='last_asylum' and x['kind']=='主城外观':
  print(json.dumps({k:x.get(k) for k in ['key','name','resource_keys','model_assets']},ensure_ascii=False)[:1800])
for typ in ['animation','vfx']:
 d=json.loads((CACHE/'last_asylum/march_motion'/typ/'index.json').read_text(encoding='utf-8'));print(typ,'groups',d.get('groups'));print('selected',json.dumps([x for x in d['items'] if any(s in json.dumps(x).lower() for s in ['castle','city','world','skin','crow','raven','ship','halloween','t32'])][:35],ensure_ascii=False)[:7500])
