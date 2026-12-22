import json
from probe_sources import ROOT, table, select

d=json.loads((ROOT/'evidence/p2_rows.json').read_text(encoding='utf-8'))
templates=[r for r in d['activity_ui_template'] if r['A_INT_id'] in ['21191325','21191704']]
print('TEMPLATES',json.dumps(templates,ensure_ascii=False,indent=2))
mid=set()
for r in templates:
    print('module expr',r['A_ARR_modules'])
    mid.update(str(x) for x in json.loads(r['A_ARR_modules']))
print('MODULES',json.dumps([r for r in d['activity_ui_module'] if r['A_INT_id'] in mid],ensure_ascii=False,indent=2))
print('IAP first',json.dumps(d['iap_config'][:3],ensure_ascii=False,indent=2))
print('SPECIAL',json.dumps(d['activity_special'],ensure_ascii=False,indent=2))
print('BOSS first,last',json.dumps(d['activity_monopoly_monster'][:2]+d['activity_monopoly_monster'][-2:],ensure_ascii=False,indent=2))
