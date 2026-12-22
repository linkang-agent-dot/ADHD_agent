"""Verify gift-group identity without confusing Gift.ID with giftid."""
import json
from datetime import datetime
from pathlib import Path
from palmon_probe import BASE, rows, language
OUT=Path(__file__).resolve().parent.parent/'Palmon'
lang=language(); box=next(r for r in rows('item') if r['ID']==939)
assert box['para']==[2150] and box['itemtype']==23
assert lang[box['itemname']]=='营地装扮自选箱' and '选择' in lang[box['remarks']]
gift=[r for r in rows('gift') if r['giftid']==2150]
assert len(gift)==10 and all(r['type']==13 and r['count']==1 for r in gift)
skins={r['id']:r for r in rows('castle_skin')}
for row_id,skin_id in [(16102,10102101),(16103,10102201)]:
    assert next(r for r in gift if r['ID']==row_id)['para']==skin_id
    assert skins[skin_id]['time_limit']==0 and '永久' in lang[skins[skin_id]['item_describe']]
assert '圣诞' in lang[skins[10102201]['item_describe']]
assert not any(r['giftid']==10056 for r in rows('gift'))
assert next(r for r in rows('gift') if r['ID']==10056)['giftid']!=10056
follow=json.loads((OUT/'source_followup_candidates.json').read_text(encoding='utf-8'))
assert any(r['table']=='drop' and r['rows']==3981 for r in follow['scopes'])
assert any(r['table']=='activity_battlepass_gift' and r['rows']==5240 for r in follow['scopes'])
assert not any(r['para']==939 for r in rows('gift'))
assert not any(r['para']==939 for r in rows('drop'))
sources=[]
for f in sorted(BASE.rglob('*.receipt.json')):
    r=json.loads(f.read_text(encoding='utf-8')); p=Path(r['output'])
    assert r['http']==200 and r['exit']==0 and p.stat().st_size==r['bytes_downloaded']
    sources.append({'file':str(p),'gamelab_url':'https://gamelab.tap4fun.com'+r['project_or_file'],'bytes':p.stat().st_size,'downloaded_at':r['at_end'],'role':'historical_reference' if p.name=='monet_guide.md' else 'primary'})
(OUT/'source_manifest.json').write_text(json.dumps({'version':'0.5.465 / language494','sources':sources},ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'probe_evidence.json').write_text(json.dumps({'box939':box,'giftid2150':gift,'season_skins':{k:skins[k] for k in [10102101,10102201,10200701]},'giftid_vs_ID_gap':True},ensure_ascii=False,indent=2),encoding='utf-8')
result={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS_WITH_GAPS','source_files':len(sources),'source_bytes':sum(s['bytes'] for s in sources),'choice_group_count':10,'followup_tables':len(follow['scopes']),'followup_rows':sum(r['rows'] for r in follow['scopes']),'limitations':['box939 acquisition unresolved after inspected Gift/Drop para and selected reward tables; not whole-project absence','default_count2 not interpreted as two selections','BP reward references unresolved; dropid10056 name match does not establish binding','no runtime schedule/prices/grants']}
(OUT/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
