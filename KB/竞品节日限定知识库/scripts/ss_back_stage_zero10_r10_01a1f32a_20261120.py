"""Prepare retained zero-script retry10 using exact old source graphs and fresh R10 pixel-fit host."""
import json,hashlib,shutil,os
from pathlib import Path
from datetime import datetime
S=Path(__file__).resolve().parent;E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');U=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');D=S.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ids=['29200964','29201135','29201279','29201283','29201335','29201338','29201363','29201368','29201378','29201517']
scope=read(D/'范围与进度.json');active={r['id'] for r in scope['records'] if not r.get('delegated_to') and not r['qualified']};assert set(ids)<=active
audit={r['id']:r for r in read(D/'后半原prefab动态审计.json')['records']};assert all(audit[sid]['has_dynamic'] and not audit[sid]['original_attached_scripts'] for sid in ids)
host=E/'原生输入/ss_back_fxquality7_r10';out=E/'原生输入/ss_back_zero10_r10';assert not out.exists()
assert shutil.disk_usage('D:/').free>=5*2**30
out.mkdir();(out/'requests').mkdir();(out/'original-bundles').mkdir();runs=[];graphs=[];rows=[];sources={};bundles={}
for name in ['SsOriginalCapture.apk','device_batch.py','png_probe.py','semantic-source.json']:shutil.copyfile(host/name,out/name)
shutil.copytree(host/'runtime-source',out/'runtime-source')
for sid in ids:
 matches=[p for p in (U/'原生输入').glob('ss_bulk_00*_v4') if (p/'requests'/(sid+'-cycle.json')).is_file()];assert len(matches)==1
 source=matches[0];identity=read(source/'input.json');graph=Path(identity['original_PPtr_closure']);assert sha(graph)==identity['original_PPtr_closure_sha256']
 row=next(r for r in read(graph)['records'] if r['id']==sid);assert row['all_original_PPtrs_resolved'] and not row['object_type_counts'].get('MonoBehaviour',0)
 rows.append(row);graphs.append(dict(id=sid,source_graph=str(graph),source_graph_sha256=sha(graph)))
 original=next(r for r in read(source/'batch.json')['runs'] if r['id']==sid);assert 0<original['seconds']<=180
 runs.append(original);sources[sid]=dict(source_input=str(source),source_input_sha256=sha(source/'input.json'),source_cycle_request_sha256=sha(source/'requests'/(sid+'-cycle.json')),source_root_prefab=audit[sid]['source_path'],source_root_sha256=audit[sid]['source_sha256'])
 for label in ('diagnostic','cycle'):
  cfg=read(source/'requests'/(sid+'-'+label+'.json'));assert cfg['rootPath']==row['resource_key']
  cfg.update(expectedScripts=[],pixelFit=True,padding=1.35)
  if label=='diagnostic':cfg['seconds']=3
  (out/'requests'/(sid+'-'+label+'.json')).write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf-8')
  for b in cfg['bundles']:
   src=source/'original-bundles'/b['file'];assert sha(src)==b['sha256'];target=out/'original-bundles'/b['file']
   if target.exists():assert sha(target)==b['sha256']
   else:os.link(src,target)
   bundles[b['file']]=b
graph_path=out/'original_object_closure.json';graph_path.write_text(json.dumps(dict(records=rows,source_graphs=graphs,union_bundle_count=len(bundles),union_bundle_ids=sorted(int(f.split('.')[0]) for f in bundles),union_bundle_bytes=sum((out/'original-bundles'/f).stat().st_size for f in bundles),all_original_PPtrs_resolved=True,source_scripts_removed=False,source_modified=False),ensure_ascii=False,indent=2),encoding='utf-8')
proof_path=out/'zero_original_script_proof.json';proof_path.write_text(json.dumps(dict(ids=ids,original_attached_scripts_count=0,source_roots=sources,source_graphs=graphs,source_prefab_bytes_unchanged=True,new_qualification_count=0),ensure_ascii=False,indent=2),encoding='utf-8')
identity=read(host/'input.json');identity.update(revision=out.name,sha256=sha(out/'SsOriginalCapture.apk'),original_PPtr_closure=str(graph_path),original_PPtr_closure_sha256=sha(graph_path),original_script_closure=str(proof_path),original_script_closure_sha256=sha(proof_path),source_roots=sources,original_attached_scripts_count=0,semantic_source=str(out/'semantic-source.json'),semantic_source_sha256=sha(out/'semantic-source.json'),hostScreenSleepTimeout='Original private R10 tool NeverSleep, active period only, no persistent Android setting',scope_note='Ten exact retained source roots contain zero scripts. R10 only changes neutral preview fixed framing and retains original sources/inventory/timing. No source mesh/material/shader exceptions added; original invalid active materials still fail. No qualification until native and actual GIF review.',new_qualification_count=0)
(out/'input.json').write_text(json.dumps(identity,ensure_ascii=False,indent=2),encoding='utf-8');(out/'batch.json').write_text(json.dumps(dict(runs=runs,scope='Retained91 zero-script retry10; no delegated or already qualified roots'),ensure_ascii=False,indent=2),encoding='utf-8')
p=D/'零脚本10_R10待运行.json';p.write_text(json.dumps(dict(at=datetime.now().astimezone().isoformat(),input=str(out),ids=ids,seconds=[r['seconds'] for r in runs],bundles=len(bundles),source_MiB=sum((out/'original-bundles'/f).stat().st_size for f in bundles)/2**20,job=None,new_qualified_count=0),ensure_ascii=False,indent=2),encoding='utf-8');print(p.read_text(encoding='utf-8'))
