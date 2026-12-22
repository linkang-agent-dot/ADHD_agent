"""Prepare one changed-condition native candidate, never submit below10 batch."""
raise SystemExit('Retired: 940 renderMode4 is Mesh, not None; job280ff4 failed original-null material. See940 failure correction. No restage or resubmit.')

import json,hashlib,os,shutil
from pathlib import Path
from datetime import datetime
D=Path('D:/CompetitorRender/SSHard15_01a1f6a7_20261120');O=D/'余10原源闭包';H=D/'原生输入/ss_hard_first10_r14b_2355';T=D/'待合批/29200940_R14b';assert not T.exists()
rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
row=next(r for r in rd(O/'十根原对象引用闭包.json')['records'] if r['id']=='29200940');pr=next(r for r in rd(O/'十根原生渲染输入预检.json')['records'] if r['id']==row['id']);assert row['all_original_PPtrs_resolved'] and not row['unsupported_MonoBehaviour']
logical={r['catalog']['id']:r for r in rd(O/'原逻辑依赖已解包.json')['records']};root=next(r for r in rd(O/'十根与依赖下载计划_原生组件10.json')['selected_roots'] if r['id']==row['id']);nulls=[]
for x in rd(D/'只读准备/原空材质三根_完整PS与Renderer.json'):
 if x['id']!=row['id']:continue
 for r in x['rows']:
  if any(not p['m_PathID'] for p in r['renderer']['m_Materials']):
   assert r['renderer']['m_RenderMode']==4 and not r['system']['TrailModule']['enabled'];nulls.append(dict(path=r['path'],original_render_mode='None',trails_enabled=False,original_materials=r['renderer']['m_Materials']))
assert len(nulls)==3
assert shutil.disk_usage('D:/').free>=5*2**30+row['bundle_bytes']+64*2**20
(T/'requests').mkdir(parents=True);(T/'original-bundles').mkdir()
for b in row['logical_bundle_ids']:
 r=logical[b];p=Path(r['path']);q=T/'original-bundles'/f'{b}.unity3d';assert sha(p)==r['sha256']
 # Reuse already staged byte-identical file if present, otherwise copy original.
 candidates=list((H/'original-bundles').glob(f'{b}.unity3d'))
 source=candidates[0] if candidates else p;assert sha(source)==r['sha256']
 os.link(source,q) if source.drive.lower()==q.drive.lower() else shutil.copyfile(source,q)
cfg=dict(skinId=row['id'],rootBundle=root['bundle']['name'],rootPath=row['resource_key'],bundles=[dict(name=logical[b]['catalog']['name'],file=f'{b}.unity3d',sha256=logical[b]['sha256']) for b in row['logical_bundle_ids']],fps=12,width=768,height=768,expectedParticles=len(pr['systems']),expectedAnimators=len(pr['animators']),expectedSprites=pr['component_counts'].get('SpriteRenderer',0),expectedScripts=[],sourceInactiveU2D=[],sourceInactiveSorting=[],expectedOriginalNullMeshSlots=[],seconds=max(6,max(s['lengthInSec'] for s in pr['systems']),max((c['muscle_stop']-c['muscle_start'] for c in row['original_clips']),default=0)),padding=1.35,pixelFit=True,cameraEuler=dict(x=45,y=45,z=0))
for label,capture in [('diagnostic',False),('cycle',True)]:
 x=dict(cfg,runId=row['id']+'-'+label,capture=capture);x['seconds']=cfg['seconds'] if capture else 3;(T/'requests'/(row['id']+'-'+label+'.json')).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
proof=dict(at=datetime.now().astimezone().isoformat(),id=row['id'],status='准备完成·不足10不提交',request_seconds=cfg['seconds'],original_null_particle_slots=nulls,changed_condition='旧V8在原renderModeNone空PS槽被拒；复用R14b保留None与原null且跳过无渲染器，不改材质/原源，不做same-condition retry',source_closure=str(O/'十根原对象引用闭包.json'),source_closure_sha256=sha(O/'十根原对象引用闭包.json'),unchanged_APK=str(H/'SsOriginalCapture.apk'),APK_sha256=sha(H/'SsOriginalCapture.apk'),bundles=len(cfg['bundles']),prior_failures_not_reset=True,submitted=False,qualified=False,need='须与其他未录根合至10–20款；主城窗已明确无稳定8–18根可让渡，不能拿已录凑数')
(T/'来源与待合批.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(proof,ensure_ascii=False))
