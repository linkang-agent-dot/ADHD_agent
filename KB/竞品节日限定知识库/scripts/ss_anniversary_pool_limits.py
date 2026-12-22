"""Check old-name gacha refs before keeping anniversary acquisition unresolved."""
import csv
import json
from datetime import datetime
from pathlib import Path

BASE=Path('D:/gamelab_cache/State_of_Survival/probe_20261116/tables')
OUT=Path(__file__).resolve().parent.parent/'StateOfSurvival'
def rows(name):
    return list(csv.DictReader((BASE/(name+'.csv')).open(encoding='utf-8-sig',newline='')))
items=rows('itemlist'); by_id={r['InternalId']:r for r in items}
target_ids=['224880','224881','224882','224883','224884','224885','225213']
targets=[by_id[x] for x in target_ids]
symbols=[r['Id'] for r in targets]
boxes=[r for r in items if r not in targets and any(s in r.get('Para1','') for s in symbols)]
assert {r['InternalId'] for r in boxes}=={'225356','225357'}
scope=['activity_points_lottery_group','activity_points_lottery_pool_set',
       'activity_linkage_2023residentevil_gacha_control','activity_linkage_2023residentevil_gacha_drop_main']
scans=[]
for name in scope:
    data=rows(name)
    matches=[r for r in data if any(x in str(r) for x in target_ids+['225356','225357'])]
    assert not matches
    scans.append({'table':name,'rows':len(data),'target_numeric_reference_matches':matches})
meta=json.loads((BASE/'meta.json').read_text(encoding='utf-8'))
assert meta['tables']['activity_points_lottery_pool_set']['refs']['GachaControlId']=='ActivityLinkage_2023residentevilGachaControlConfig'
proof={'at':datetime.now().astimezone().isoformat(timespec='seconds'),
       'result':'INSUFFICIENT_FOR_ACQUISITION_CHAIN','target_items':targets,'candidate_boxes':boxes,'scope':scans,
       'limits':['old 2023residentevil names were explicitly checked, not skipped by 2026 name search',
                 'no target reference in these four tables is not proof of no acquisition elsewhere',
                 'candidate guard choice boxes include the target but their source is not resolved',
                 'no active server group, dynamic reward payload or full gacha algorithm captured']}
(OUT/'anniversary_pool_limits.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':proof['result'],'scanned_rows':sum(x['rows'] for x in scans),'candidate_boxes':[x['InternalId'] for x in boxes],'new_case_added':False},ensure_ascii=False))
