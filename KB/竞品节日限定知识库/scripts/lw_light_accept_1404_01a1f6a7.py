import hashlib,json
from datetime import datetime
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';C=A/'LW角色发黑_01a1f6a7';D=C/'冲刺_1356';E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));now=datetime.now().astimezone().isoformat()
approval={'received_at':now,'dispatch':'2026-11-20 14:04 leader linkang-25, user-forwarded','verdict':'approved','ids':['16166','16216','16054'],'scope':'V28 original lighting fix approved after same-camera same-frame review; batch affected LW and report each10 old/new before leader approves media replacement','sample_packet_sha256':'daf3715ce3cd0b465ad01a5a431b57ad1431980674e6315c092373cb68040b5d','quote':'角色从纯黑恢复原色，特效/场景不变','formal_replacements_authorized_by_this_receipt':False}
(D/'V28修法已批_1404.json').write_text(json.dumps(approval,ensure_ascii=False,indent=2),encoding='utf-8')
s=read(D/'状态.json');s['LW_color_approval'].update(status='approved',evidence=str(D/'V28修法已批_1404.json'));s.update(checkpoint_at=now,current_phase='V28 three-color fix approved by latest received14:04; starting exact10 original LW Timeline native rerenders');(D/'状态.json').write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding='utf-8')
stage=read(E/'冲刺准备_第一10/sample_stage.json')
for row in stage['records']:
 p=Path(row['input'])/'input.json';m=read(p);m.update(color_approval_status='approved',color_approval_evidence=str(D/'V28修法已批_1404.json'),offline_preparation_only=False);p.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
risk=read(A/'LW角色发黑_修复清单_20261120.json')
receipt={'at':now,'audit_source':str(A/'LW角色发黑_修复清单_20261120.json'),'audit_sha256':hashlib.sha256((A/'LW角色发黑_修复清单_20261120.json').read_bytes()).hexdigest(),'candidate_ids':risk['repair_candidate_ids'],'candidate_count':len(risk['repair_candidate_ids']),'approved_samples':approval['ids'],'next10':stage['ids'],'scope_note':'98 exact risk candidates from314 previously approved LW; 280 have character Shader. Source ownership is not fresh website inventory. Not all candidate colors proven wrong. Same IDs retained; do not change webpage.','website_checked':False}
(D/'受影响精确清单_1404.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
header='> 最新收到14:04：leader已看三款同机位同帧并批准V28原样修法，颜色门槛已通过。先LW批量，每10款旧/新接触表另报批后交夜班替换，正式替换仍0；SS40此前已交齐，无需重做。执行与精确98候选/第一10见冲刺_1356；下方pending均属历史。\n\n'
for p in [C/'README.md',D/'README.md']:
 t=p.read_text(encoding='utf-8-sig')
 if not t.startswith('> 最新收到14:04：'):p.write_text(header+t,encoding='utf-8')
print(json.dumps({'approved':approval['ids'],'next10':stage['ids'],'risk_ids':risk['repair_candidate_ids'],'frames':[(r['id'],r['old_record']['details'].get('frames',r['old_record']['details'].get('original_source_frames'))) for r in stage['records']]},ensure_ascii=False))
