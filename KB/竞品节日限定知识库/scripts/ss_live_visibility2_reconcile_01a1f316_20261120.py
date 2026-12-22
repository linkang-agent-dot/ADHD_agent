"""Reconcile new self-reviewed unapproved media with live pointers; never rewrite frozen reviewed batches."""
import hashlib,json
from collections import Counter
from datetime import datetime
from pathlib import Path
from ss_scope_guard_01a1f316_20261120 import current_scope
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
scope=current_scope();root=read(A/'manifest.json');done={r['id'] for r in root['records'] if r['id'] in scope['active'] and r.get('qualified')};assert len(done)==26 and not done&scope['completed'];p=read(A/'当前剩余.json');m=read(Path(p['manifest']));remaining=[r for r in m['records'] if r['id'] in scope['active']-done];assert {r['id'] for r in remaining}==scope['active']-done and len(remaining)==127
D=A/'当前剩余_前段Visibility2自验后';assert not D.exists();D.mkdir();at=datetime.now().astimezone().isoformat()
for rec in remaining:write(D/'逐款JSON'/(rec['id']+'.json'),rec)
m.update(at=at,self_verified_count=len(done),own_leader_pending_count=len(done),remaining_count=len(remaining),ids=[r['id'] for r in remaining],records=remaining,counts=dict(Counter(r['blocker'] for r in remaining)));write(D/'manifest.json',m);write(A/'当前剩余.json',dict(p,at=at,manifest=str(D/'manifest.json'),sha256=sha(D/'manifest.json'),remaining=len(remaining),own_pending_review=len(done),counts=m['counts']))
index=A/'待审索引_前段Visibility2后26款/manifest.json';write(index,{'at':at,'ids':sorted(done),'records':[r for r in root['records'] if r['id'] in done],'leader_pending_count':26,'ready_for_gallery':False,'newly_self_qualified_ids':['29200668','29200712'],'old_media_replacement_only_ids':['29201178'],'completed30_excluded':True});write(A/'当前待审索引.json',{'at':at,'manifest':str(index),'count':26,'approved30_excluded':True})
reg=read(A/'批量原生作业.json');reg['jobs']['VN2'].update(released=True,native_status='passed',encode_status='passed',tool_uninstalled=True,viewer_present_after=False,visual_pass_ids=['29200668','29200712']);write(A/'批量原生作业.json',reg)
statefile=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(statefile);assert len(state['qualified_events'])==252;state.update(checkpoint_at=at,SS_own_assigned_self_verified_ids=sorted(done),SS_own_leader_pending_count=26,phase='1178近景回补待批不新增；前157 VN2两根668/712自验已交原生高细节prefab中性预览，新增A2，工具均卸载归还。已批30不动；LZ未批153=26自验待批+127未过。前段新认领Visibility10取源已闭合中，V10编译因其他headless占用尚未启动。');write(statefile,state)
print(json.dumps({'own_unapproved':153,'self_reviewed_pending':26,'remaining':127,'counts':m['counts'],'production_events':252,'new_A_B_C':[2,0,0],'replacement1178_counted_as_new':False},ensure_ascii=False))
