"""Apply the actual 21:56 approval and 22:15 front-half dispatch, without changing the ledger."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;STAGE=ROOT/'美术资产/交付暂存/A主城_20261119'
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
manifest_path=STAGE/'manifest_LW原DLC首批10条_修订.json';manifest=read(manifest_path)
qa=read(STAGE/'核验_LW首批10条_修订.json');assert qa['passed'] and qa['appearance_count']==6
proofs=[]
for folder in [Path(r'C:\ADHD_agent\CodexDispatch\inbox'),Path(r'C:\ADHD_agent\CodexDispatch\delivered')]:
    if not folder.is_dir():continue
    for file in folder.glob('01a1f32a-4bea-7b42-981d-5548556a8442__*.md'):
        text=file.read_text(encoding='utf-8')
        if text.startswith('# 指令 2026-11-19 21:56') or text.startswith('# 指令 2026-11-19 22:15'):
            proofs.append({'source':str(file),'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'instruction':text})
assert any('ready_for_gallery' in p['instruction'] for p in proofs)
assert any('前 172' in p['instruction'] for p in proofs)
for r in manifest['records']:
    assert r['qualified'];r.update(leader_verdict='通过',leader_approved=True,leader_approved_at='2026-11-19 21:56',ready_for_gallery=True)
for a in manifest['appearances']:a.update(leader_verdict='通过',leader_approved=True,ready_for_gallery=True)
manifest.update(leader_verdict='通过',leader_approved_at='2026-11-19 21:56',ready_for_gallery=True,
                acceptance_note='原源/机位/主体/粒子/边界由leader21:56确认；后续纯底RGB量化修正沿用相同原帧/时序/裁切，fresh核验通过；当前最大3130092B仍≤3MiB')
manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
current=STAGE/'LastWar首批_GIF纯底修订';(current/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
for r in manifest['records']:(current/'逐款JSON'/(r['id']+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
(STAGE/'leader验收_LW首批_2156.json').write_text(json.dumps({'approved':True,'configuration_count':10,'appearance_count':6,'proofs':proofs,'manifest':str(manifest_path)},ensure_ascii=False,indent=2),encoding='utf-8')
ledger=STAGE/'主城判定总账_第4轮.json';digest=hashlib.sha256(ledger.read_bytes()).hexdigest()
other=read(STAGE/'LW_后半_01a1f316/范围与避撞.json');assert digest==other['source_ledger_sha256']
rows=[r for r in read(ledger)['records'] if r['game']=='Last War' and r['has_dynamic']=='是' and r.get('source_audit_round4')]
assert len(rows)==344
done={r['id'] for r in manifest['records'] if r['qualified']};front=[]
for i,r in enumerate(rows[:172],1):
    source=r['source_audit_round4'];front.append({'ordinal':i,'key':r['key'],'id':source['id'],'name':source['name'],'configured_root':source['configured_root'],'done':source['id'] in done})
assert front[-1]['id']=='16145' and other['start_ordinal']==173 and len(done)==10
assert done<={r['id'] for r in front}
first=next(r for r in front if not r['done'])
scope={'owner':'01a1f32a-4bea-7b42-981d-5548556a8442','authority':'leader22:15','source_ledger':str(ledger),'source_ledger_sha256':digest,
       'selection':other['selection'],'start_ordinal':1,'end_ordinal':172,'count':172,'last_boundary':front[-1],
       'first_other_boundary':{'ordinal':173,'id':rows[172]['source_audit_round4']['id'],'owner':'01a1f316'},
       'progress_cursor':'non-contiguous; never claim first10 contiguous are done','done_configurations':10,'done_appearances':6,'remaining_configurations':162,
       'done_ids':sorted(done,key=int),'first_unfinished':first,'current_work':'Original SimpleAnimation source restore; first runtime targets10011/10013; Timeline/Animator still pending','records':front}
(STAGE/'LW_前半_范围与进度.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'ready_for_gallery':True,'approved_configurations':10,'approved_appearances':6,'front_range':[1,172],'last_id':'16145','remaining':162,'first_unfinished':first},ensure_ascii=False))
