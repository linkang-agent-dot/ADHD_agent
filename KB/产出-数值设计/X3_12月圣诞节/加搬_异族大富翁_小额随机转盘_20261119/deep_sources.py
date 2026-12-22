"""Join P2 activity -> package -> IAP -> priced template / random drop, without changing sources."""
import collections
import json
from probe_sources import ROOT, CFG, table, select

d=json.loads((ROOT/'evidence/p2_rows.json').read_text(encoding='utf-8'))
iap_ids={r['A_INT_id'] for r in d['iap_config']}
iap_ids.update(map(str,range(2013500310,2013500340)))
iap_ids.update(map(str,range(2013510338,2013510386)))
iap_ids.update(['2011500352','2013450100','2013450120'])
iaps=select('iap_config',iap_ids)
templates=[r for r in table('iap_template') if r['A_INT_config_id'] in iap_ids]
drop_ids=set()
for r in iaps:
    for s in json.loads(r['A_ARR_iap_status'] or '[]'):
        if s['typ']=='drop': drop_ids.add(str(s['id']))
drops=select('activity_drop',drop_ids)
res={'iap_config':iaps,'iap_template':templates,'activity_drop':drops}
for name in ['activity_monopoly_monster_buff','activity_monopoly_monster_skill','activity_monopoly_magic_dice']:
    res[name]=table(name)
for name in ['activity_item_exchange','activity_task','activity_monopoly_gacha_reward']:
    if (CFG/(name+'.tsv')).exists():
        ids={str(c['id']) for a in d['activity_config'] for c in json.loads(a['A_ARR_activity_components'])}
        res[name]=select(name,ids)
        if name=='activity_monopoly_gacha_reward':
            res[name]=[r for r in table(name) if r['A_INT_map_id']=='21510014']
(ROOT/'evidence/p2_deep_rows.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf-8')
act=next(a for a in d['activity_config'] if a['A_INT_id']=='21127377')
pkg_ids={str(x['id']) for x in json.loads(act['A_ARR_activity_components'])}
active_iap={r['A_INT_iap'] for r in d['activity_package'] if r['A_INT_id'] in pkg_ids}
print('21127377 IAP:',sorted(active_iap,key=int))
for t in templates:
    if t['A_INT_config_id'] in active_iap:
        print('SMALL', json.dumps({k:t[k] for k in ['_line','A_INT_id','A_INT_config_id','N_STR_temp_desc','A_FLT_price','A_MAP_limit','A_ARR_other_items']},ensure_ascii=False))
for r in drops:
    if r['A_INT_id'] in ['21241893','21241894','21241895','21241896','21241897','21241898']:
        print('DROP',json.dumps(r,ensure_ascii=False))
print('MONSTER templates')
for t in templates:
    if 2013510338 <= int(t['A_INT_id']) <= 2013510385:
        print(json.dumps({k:t[k] for k in ['_line','A_INT_id','A_INT_config_id','N_STR_temp_desc','A_FLT_price','A_MAP_limit','A_ARR_other_items']},ensure_ascii=False))
print('OTHER tables',{k:len(v) for k,v in res.items()})
