"""Reconcile only our front-half staged manifests; approval and candidates stay separate."""
import argparse,json,subprocess,sys
from datetime import datetime
from pathlib import Path
STAGE=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119'
ap=argparse.ArgumentParser();ap.add_argument('--current-work');args=ap.parse_args()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
target=STAGE/'LW_前半_范围与进度.json';scope=read(target)
owned={r['id'] for r in scope['records']}
manifests=[STAGE/'manifest_LW原DLC首批10条_修订.json']
manifests.extend(sorted(STAGE.glob('LastWar*_原Default与特效周期/manifest.json')))
manifests.extend(sorted(STAGE.glob('LastWar原Simple_*/manifest.json')))
manifests.extend(sorted(STAGE.glob('LastWar原World特效_*/manifest.json')))
manifests.extend(sorted(STAGE.glob('LastWar原Trail_*/manifest.json')))
manifests.extend(sorted(STAGE.glob('LastWar原Timeline_*/manifest.json')))
manifests.extend(sorted(STAGE.glob('LastWar原节日_*/manifest.json')))
manifests.extend(sorted(STAGE.glob('LastWar原片段_*/manifest.json')))
manifests.extend(sorted(STAGE.glob('LastWar原Nova_*/manifest.json')))
manifests.extend(sorted(STAGE.glob('LastWar原管理器_*/manifest.json')))
manifests.extend(sorted(STAGE.glob('LastWar原空槽诊断_*/manifest.json')))
approved={};candidates={};appearances=set();proof=[]
for path in manifests:
    data=read(path)
    for record in data['records']:
        sid=record['id'];assert sid in owned
        if not record.get('qualified'):continue
        appearance=record.get('appearance_id',sid)
        if record.get('ready_for_gallery'):approved[sid]=appearance
        else:candidates[sid]=appearance
    proof.append(str(path))
for sid in approved:candidates.pop(sid,None)
for row in scope['records']:
    row['done']=row['id'] in approved
    row['staged_self_review_pass']=row['id'] in approved or row['id'] in candidates
    row['leader_pending']=row['id'] in candidates
scope.update(updated_at=datetime.now().astimezone().isoformat(),done_configurations=len(approved),done_appearances=len(set(approved.values())),remaining_configurations=len(owned-approved.keys()),done_ids=sorted(approved),
    staged_pending_configuration_count=len(candidates),staged_pending_appearance_count=len(set(candidates.values())),staged_pending_ids=sorted(candidates),not_staged_configuration_count=len(owned-approved.keys()-candidates.keys()),manifest_sources=proof,
    current_work=args.current_work or scope.get('current_work','See per-item manifests and active-job register.'))
scope['first_unfinished']=next(r for r in scope['records'] if not r['done'])
if scope.get('delegation'):
    delegated=set(scope['delegation']['ids'])
    retained=[r for r in scope['records'] if r['id'] not in delegated and not r['staged_self_review_pass']]
    scope.update(retained_unstaged_ids=[r['id'] for r in retained],retained_unstaged_count=len(retained),retained_current_cursor=retained[0] if retained else None)
target.write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:scope[k] for k in ['done_configurations','done_appearances','staged_pending_configuration_count','staged_pending_appearance_count','not_staged_configuration_count']},ensure_ascii=False))
refresh=Path(__file__).with_name('refresh_lw_front_handoff.py');assert refresh.is_file()
subprocess.run([sys.executable,'-X','utf8',str(refresh)],check=True)
