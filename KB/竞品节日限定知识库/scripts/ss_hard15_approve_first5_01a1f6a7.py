"""Bind leader00:23 approval to the exact frozen five, never rewrite submitted evidence."""
import json,hashlib
from pathlib import Path
from datetime import datetime
D=Path('D:/CompetitorRender/SSHard15_01a1f6a7_20261120');A=Path('C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119');C=A/'SS_01a1f6a7';R=D/'交付暂存/技术15_首5_20261121';S=R/'manifest.json';Q=D/'leader已批_技术15首5_0023';assert not Q.exists()
rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();frozen=sha(S);assert frozen=='2cfc386b0aaf34f3f915184e2aff52a4305f3cff1c3021f3c4060c66cc62fca4';m=rd(S);assert set(m['ids'])=={'29200526','29200597','29201669','29200647','29200648'};rows=[]
for src in m['records']:
 r=json.loads(json.dumps(src))
 for k in ['cover','detail','mp4','original_frames']:
  p=R/r[k]['path'];assert p.is_file() and sha(p)==r[k]['sha256'] and p.stat().st_size==r[k]['bytes'];r[k]['path']=str(p)
 r.update(leader_verdict='approved',ready_for_gallery=True,approval_dispatch_at='2026-11-21T00:23:00+08:00',publication_receipt_received=False,original_source_color_retained=True)
 rows.append(r)
now=datetime.now().astimezone().isoformat();out=dict(at=now,authority='leader linkang-25 2026-11-21 00:23：技术15首5全过，原洋红/原色未补改，已转夜班',ids=m['ids'],count=5,records=rows,source_manifest=str(S),source_manifest_sha256=frozen,ready_for_gallery=True,leader_verdict='approved',full_world_Night_equivalence=False,publication_receipts_received=0,source_freeze_unchanged=True,new_native_count_from_approval=0,new_self_review_count_from_approval=0,new_AWM_jobs=0,website_written_by_this_window=False)
Q.mkdir();p=Q/'approved_manifest.json';p.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');assert sha(S)==frozen
(Q/'README.md').write_text('# 技术15首5 · leader00:23已批\n\n精确ID：'+', '.join(m['ids'])+'。原洋红/原色未补改；日间默认形态·夜间灯效未还原，1669原生偏小标签保留。\n\n`approved_manifest.json`绑定原冻结manifest和四类媒体SHA。已转夜班，不等于已上线；收到精确媒体发布回执后才可清本批原帧。冻结报审及原媒体不改，不重计新增。\n',encoding='utf-8')
state=rd(D/'状态.json');state['leader_approved_ids']=m['ids'];state['approval_events']=state.get('approval_events',[])+[dict(at=now,authority_dispatch_at='2026-11-21T00:23:00+08:00',ids=m['ids'],manifest=str(p),sha256=sha(p))];state['at']=now
for r in state['records']:
 if r['id'] in m['ids']:r.update(status='leader已批·待夜班上线回执',leader_verdict='approved',ready_for_gallery=True,approved_manifest=str(p),approved_manifest_sha256=sha(p))
(D/'状态.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8');(C/'技术15_首5_已批.json').write_text(json.dumps(dict(at=now,ids=m['ids'],approved_manifest=str(p),approved_manifest_sha256=sha(p),publication_receipts_received=0),ensure_ascii=False,indent=2),encoding='utf-8')
for target in [D/'README.md',C/'README.md',C/'技术15_接管_当前.md']:
 t=target.read_text(encoding='utf-8-sig');note='<!-- TECH15_APPROVED_FIRST5_0023 -->\n首5已获leader00:23批准：29200526/29200597/29201669/29200647/29200648；待夜班精确上线回执。已批入口D:/CompetitorRender/SSHard15_01a1f6a7_20261120/leader已批_技术15首5_0023/approved_manifest.json。以下旧待批为报审时状态，媒体/冻结报审不改。剩余940待合批、9施工中，继续满5报审。\n\n';assert note.split('\n')[0] not in t;target.write_text(note+t,encoding='utf-8')
p2=A/'SS_01a1f316/分工_SS_20261120.md';t=p2.read_text(encoding='utf-8-sig');p2.write_text('<!-- TECH15_APPROVED5_0023_6A7 -->\n6a7技术15首5=29200526/29200597/29201669/29200647/29200648，leader00:23全批并转夜班；原色不改、冻结媒体不改，批准不冒充上线/新增。剩940待合批、9施工中，仍归6a7。已批manifest D:/CompetitorRender/SSHard15_01a1f6a7_20261120/leader已批_技术15首5_0023/approved_manifest.json。\n\n'+t,encoding='utf-8')
print(json.dumps(dict(approved=p.as_posix(),sha256=sha(p),ids=m['ids'],source_freeze_unchanged=sha(S)==frozen),ensure_ascii=False))
