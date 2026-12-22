"""Apply latest explicit task order; keep prior ownership and frozen LW review unchanged."""
import hashlib,json
from datetime import datetime
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';D=A/'SS_01a1f6a7';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
release=A/'SS_后半_01a1f32a/让渡Night20给01a1f6a7_1107.json';r=read(release);scope=read(D/'范围与进度.json');assert r['new_owner']=='01a1f6a7' and set(r['ids'])<=set(scope['ids']) and len(r['ids'])==20 and scope['native_jobs']==[]
shared=A/'SS_01a1f316/分工_SS_20261120.md';old=shared.read_text(encoding='utf-8');marker='<!-- PRIORITY_NIGHT20_1111_01a1f6a7 -->';assert marker not in old
text=marker+'\n# 当前执行顺序：01a1f6a7 先做主城窗让渡 Night20\n\n按最新收到 leader11:11 指令，本窗优先执行以下已认领二十根（无重复认领、无在途）：'+','.join(r['ids'])+'。\n\n原持有人的释放回执：`SS_后半_01a1f32a/让渡Night20给01a1f6a7_1107.json`。本窗另外前窗让渡二十根保留归属、后排；LW受光三款已交待颜色复核，先暂停扩批。总归属仍173+91+40+已批10，不将执行优先级误算为归属回退。先继续原Night链恢复，禁止空实现/删组件/猜测强开主体。\n\n---\n\n'
assert shared.read_text(encoding='utf-8')==old;shared.write_text(text+old,encoding='utf-8')
scope.update(at=datetime.now().astimezone().isoformat(),status='active_priority_Night20_original_runtime_recovery',active_ids=r['ids'],deferred_ids=[sid for sid in scope['ids'] if sid not in r['ids']],priority_authority='leader11:11 latest received: finish transferred back20 SS before LW repair',priority_release=str(release),priority_release_sha256=hashlib.sha256(release.read_bytes()).hexdigest())
(D/'范围与进度.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'active_ids':r['ids'],'deferred_count':len(scope['deferred_ids']),'shared_top_written':True,'native_jobs':[]},ensure_ascii=False))
