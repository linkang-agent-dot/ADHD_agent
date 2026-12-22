"""Apply the explicit leader23:25 approval, without approving subsequent candidates."""
import json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
STAGE=ROOT/'美术资产/交付暂存/A主城_20261119'
source=Path(r'C:\ADHD_agent\CodexDispatch\delivered\01a1f32a-4bea-7b42-981d-5548556a8442__1119-232551__queued1119-2325.md')
raw=source.read_bytes();message=raw.decode('utf-8-sig')
assert 'LW10011' in message and 'ready 置 true' in message and 'leader 过' in message
dest=STAGE/'LastWar10011_原Default与特效周期';p=dest/'manifest.json';m=json.loads(p.read_text(encoding='utf-8-sig'))
assert m['configuration_count']==1 and m['records'][0]['id']=='10011'
receipt={'authority':'leader23:25','source':str(source),'sha256':hashlib.sha256(raw).hexdigest(),'message':message,'scope':'10011 only; subsequent candidates need batch approval','future_reporting':'凑满10款一个manifest和一张接触表报一次'}
for row in m['records']+m['appearances']:
    assert row['qualified']
    row.update(leader_verdict='通过：主体完整、纸屑特效可见，触底warning可接受',ready_for_gallery=True,leader_acceptance_receipt=str(dest/'leader验收_2325.json'))
for row in m['records']:(dest/'逐款JSON'/(row['id']+'.json')).write_text(json.dumps(row,ensure_ascii=False,indent=2),encoding='utf-8')
m.update(leader_verdict='通过',ready_for_gallery=True)
p.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
(dest/'leader验收_2325.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'approved':'10011','ready_for_gallery':True,'manifest':str(p)},ensure_ascii=False))
