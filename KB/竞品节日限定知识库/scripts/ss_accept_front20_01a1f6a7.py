"""Accept the second explicit release, preserve both historical release receipts."""
import hashlib,json
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';D=A/'SS_01a1f6a7';E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120/来源证据')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
p=A/'SS_01a1f316/释放20给01a1f6a7_1110.json';r=read(p);assert r['to_session'].startswith('01a1f6a7-') and r['never_native_submitted'] and r['no_inflight_jobs']
claim=read(D/'范围与进度.json');assert len(claim['ids'])==20 and not set(claim['ids'])&set(r['ids'])
front=read(A/'SS_01a1f316/本窗193_范围与进度.json');back=read(A/'SS_后半_01a1f32a/范围与进度.json')
front_ids=set(front['ids']);back_ids={v['id'] for v in back['records'] if v.get('delegated_to')!='01a1f6a7'};ours=set(claim['ids'])|set(r['ids']);approved=set(read(A/'SS_01a1f316/leader已批_首10_0754/manifest.json')['ids'])
assert len(front_ids)==173 and len(back_ids)==91 and len(ours)==40 and len(approved)==10
assert len(front_ids|back_ids|ours|approved)==314 and sum(map(len,[front_ids,back_ids,ours,approved]))==314
records=[]
for row in r['records']:
    source=Path(row['source_bundle']);profile=Path(row['source_profile']);assert source.is_file() and sha(source)==row['source_bundle_sha256'] and sha(profile)==row['source_profile_sha256']
    pr=read(profile);assert pr['id']==row['id']
    records.append({'id':row['id'],'name':row['name'],'source_bundle':str(source),'source_sha256':sha(source),'scripts':pr['scripts'],'components':row['components']})
shared=A/'SS_01a1f316/分工_SS_20261120.md';old=shared.read_text(encoding='utf-8');marker='<!-- CLAIM_01a1f6a7_COMBINED40 -->';assert marker not in old
ids=claim['ids']+r['ids'];note=marker+'\n# 当前精确分工：前窗173／后窗91／本窗40／已批10\n\n01a1f6a7 已确认接管两窗各释放20条，均未原生录制、无在途；精确 ID：'+','.join(ids)+'。\n\n下方单次增量中的“后窗111／本窗20”已被两份释放回执叠加覆盖；314条无重叠无遗漏。认领已落顶部，先做原源及原Night逻辑，0合格新增。交付与逐款账：[SS_01a1f6a7](../SS_01a1f6a7/README.md)。\n\n---\n\n'
assert shared.read_text(encoding='utf-8')==old;shared.write_text(note+old,encoding='utf-8')
claim.update(at=datetime.now().astimezone().isoformat(),ids=ids,count=40,releases=[{'path':claim['release'],'sha256':claim['release_sha256']},{'path':str(p),'sha256':sha(p)}],active_scope_counts={'01a1f316':173,'01a1f32a':91,'01a1f6a7':40,'approved':10})
claim['records'].extend({'id':row['id'],'name':row['name'],'resource_key':row['resource_key'],'source_path':row['source_bundle'],'source_sha256':row['source_bundle_sha256'],'state':'source_audit_pending','qualified':False,'ready':False} for row in r['records'])
(D/'范围与进度.json').write_text(json.dumps(claim,ensure_ascii=False,indent=2),encoding='utf-8');E.mkdir(parents=True,exist_ok=True);(E/'前窗20_原字段复核.json').write_text(json.dumps({'release':str(p),'release_sha256':sha(p),'source_assets_mutated':False,'records':records},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'claimed':40,'ids':ids,'scope_counts':claim['active_scope_counts'],'no_overlap':True},ensure_ascii=False))
