"""Apply leader02:01 approval only to the explicitly named third batch ten."""
import hashlib,json
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;STAGE=ROOT/'美术资产/交付暂存/A主城_20261119'
dispatch=Path(r'C:\ADHD_agent\CodexDispatch\delivered\01a1f32a-4bea-7b42-981d-5548556a8442__1120-020158__queued1120-0201.md')
raw=dispatch.read_bytes();text=raw.decode('utf-8-sig');ids=set('10012 10014 10008 16010 16016 16017 16019 10017 10018 16109'.split())
assert '第三批' in text and '全部通过' in text and all(s in text for s in ids) and '主体偏小·待重取景' in text
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
write=lambda p,v:p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
batch=STAGE/'LastWar_第三批10配置10外观/manifest.json';m=read(batch)
assert m['configuration_count']==m['appearance_count']==10 and {r['id'] for r in m['records']}==ids
receipt=batch.parent/'leader验收_0201.json'
write(receipt,{'authority':'leader2026-11-20 02:01','recorded_at':datetime.now().astimezone().isoformat(),'source':str(dispatch),'sha256':hashlib.sha256(raw).hexdigest(),'message':text,'approved_ids':sorted(ids),'reframe_ids':['10008','16019'],'scope':'Only the exact third-batch ten; does not approve later batches or blocked items.'})
for path in [batch,*map(Path,m['source_manifests'])]:
    assert path.resolve().is_relative_to(STAGE.resolve());doc=read(path)
    for row in doc['records']+doc['appearances']:
        if row['id'] not in ids:continue
        assert row['qualified']
        row.update(ready_for_gallery=True,leader_verdict='通过：leader02:01第三批精确10款',leader_acceptance_receipt=str(receipt))
        if 'gap' in row:row['gap']=row['gap'].replace('待leader审查。','leader02:01已通过。')
        if row['id'] in {'10008','16019'}:
            label='主体偏小·待重取景';old=row.get('visual_warning','')
            row.update(gallery_warning=label,needs_reframing=True,visual_warning=old if label in old else (old+'；'+label).strip('；'))
    for row in doc['records']:
        if row['id'] in ids:write(path.parent/'逐款JSON'/(row['id']+'.json'),row)
    doc.update(ready_for_gallery=all(r['ready_for_gallery'] for r in doc['records']),leader_verdict='通过' if all(r['ready_for_gallery'] for r in doc['records']) else 'partial')
    write(path,doc)
print(json.dumps({'configs':10,'appearances':10,'ready_for_gallery':True,'receipt':str(receipt),'reframe_ids':['10008','16019']},ensure_ascii=False))
