"""Apply explicit leader23:48 batch approval to its ten records and source manifests."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;STAGE=ROOT/'美术资产/交付暂存/A主城_20261119'
dispatch=Path(r'C:\ADHD_agent\CodexDispatch\delivered\01a1f32a-4bea-7b42-981d-5548556a8442__1119-234810__queued1119-2348.md')
raw=dispatch.read_bytes();text=raw.decode('utf-8-sig')
assert '第二批 10 配置 7 外观' in text and '全部通过' in text and 'ready 置 true' in text
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
write=lambda p,v:p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
batch=STAGE/'LastWar_第二批10配置7外观/manifest.json';m=read(batch);assert m['configuration_count']==10 and m['appearance_count']==7
ids={r['id'] for r in m['records']};receipt=batch.parent/'leader验收_2348.json'
write(receipt,{'authority':'leader23:48','source':str(dispatch),'sha256':hashlib.sha256(raw).hexdigest(),'message':text,'approved_ids':sorted(ids),'scope':'Second batch ten only; does not approve blocked10019/16013'})
for path in [batch,*map(Path,m['source_manifests'])]:
    assert path.resolve().is_relative_to(STAGE.resolve())
    doc=read(path)
    for row in doc['records']+doc['appearances']:
        if row['id'] not in ids:continue
        assert row['qualified']
        row.update(ready_for_gallery=True,leader_verdict='通过：leader23:48第二批10配置7外观；灭世古堡略小可辨可接受',leader_acceptance_receipt=str(receipt))
    for row in doc['records']:
        if row['id'] in ids:write(path.parent/'逐款JSON'/(row['id']+'.json'),row)
    doc.update(ready_for_gallery=all(r['ready_for_gallery'] for r in doc['records']),leader_verdict='通过')
    write(path,doc)
print(json.dumps({'configs':10,'appearances':7,'ready_for_gallery':True,'receipt':str(receipt)},ensure_ascii=False))
