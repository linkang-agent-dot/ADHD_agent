"""Persist current ownership and own native/export jobs; never infer gallery readiness."""
import hashlib,json
from datetime import datetime
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';D=A/'SS_01a1f6a7';E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
scope=read(D/'范围与进度.json');jobs=read(E/'jobs.json');active=set(scope['active_ids']);assert len(active)==20
encoded={'001':{'job':'20261120-043624-34342e','input':str(E/'导出输入/ss_night20_encode_001'),'source_job':jobs['jobs']['001']['job']},'002':{'job':'20261120-043626-059304','input':str(E/'导出输入/ss_night20_encode_002'),'source_job':jobs['jobs']['002']['job']}}
for key,v in encoded.items():assert set(read(Path(v['input'])/'input.json')['ids'])<=active
(E/'encode_jobs.json').write_text(json.dumps(encoded,ensure_ascii=False,indent=2),encoding='utf-8')
scope.update(at=datetime.now().astimezone().isoformat(),status='native_recording_original_prefab_visibility_source_branch',native_jobs=[v['job'] for v in jobs['jobs'].values()],native_job_registry=str(E/'jobs.json'),encode_jobs=encoded,static_source_closure=str(E/'来源证据/Night20_原对象引用闭包.json'),static_source_closure_sha256=sha(E/'来源证据/Night20_原对象引用闭包.json'),restricted_host_semantic_source=str(E/'UnityProjectVisibilityR1/outputs/semantic-source.json'),restricted_host_semantic_source_sha256=sha(E/'UnityProjectVisibilityR1/outputs/semantic-source.json'),probe_ids=['29200821','29200875'],probe_verified_and_visually_seen=True,qualified_count=0,ready=False)
for row in scope['records']:
    if row['id'] in active:row.update(state='native_full_interval_pending_then_visual_review',qualified=False,ready=False,preview_scope='original_prefab_state_no_world_override')
(D/'范围与进度.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'native_jobs':scope['native_jobs'],'encode_jobs':encoded,'qualified_count':0,'ready':False},ensure_ascii=False))
