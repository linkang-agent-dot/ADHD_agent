import json
from pathlib import Path
P=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\last_asylum\city_presentation')
r=json.loads((P/'main_appearance_components.json').read_text(encoding='utf-8'))['components'];ob={x['id']:x for x in r};go={x['id']:x['data']['m_Name'] for x in r if x['type']=='GameObject'};trans={x['data']['m_GameObject']['m_PathID']:x for x in r if x['type'] in ['Transform','RectTransform']}
for gid,name in go.items():
 if name in ['m_model','model_root','m_floor','s_skin','m_node_fx','CastleSkinMainPanel']:
  cur=trans.get(gid);chain=[]
  while cur:
   d=cur['data'];chain.append({'go':go.get(d['m_GameObject']['m_PathID']),'type':cur['type'],'pos':d.get('m_LocalPosition'),'rot':d.get('m_LocalRotation'),'scale':d.get('m_LocalScale'),'rect':{k:d.get(k) for k in ['m_AnchorMin','m_AnchorMax','m_AnchoredPosition','m_SizeDelta','m_Pivot']} if cur['type']=='RectTransform' else None});cur=ob.get(d.get('m_Father',{}).get('m_PathID'))
  print(name,json.dumps(chain,ensure_ascii=False))
d=json.loads((P.parent/'root.json').read_text(encoding='utf-8'));print('rootitems',[(x['name'],x['dir']) for x in d['items']])
