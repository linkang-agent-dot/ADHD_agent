"""Re-record original full intervals without using one diagnostic frame as a precondition."""
import json,hashlib,os,shutil
from pathlib import Path
R=Path(__file__).resolve().parent.parent;E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';B=E/'批量303';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
dest=E/'原生输入/ss_bulk_retry_R001_v4';assert not dest.exists();dest.mkdir();(dest/'requests').mkdir();(dest/'original-bundles').mkdir();graph={'records':[],'union_bundle_ids':[],'source_graphs':[]};runs=[]
for group,sid in [('002','29200957'),('004','29201472'),('005','29201368')]:
 src=E/'原生输入'/('ss_bulk_'+group+'_v4');identity=read(src/'input.json');gp=Path(identity['original_PPtr_closure']);assert sha(gp)==identity['original_PPtr_closure_sha256'];g=read(gp);row=next(r for r in g['records'] if r['id']==sid);assert row['all_original_PPtrs_resolved'] and not row['unsupported_MonoBehaviour'];graph['records'].append(row);graph['source_graphs'].append({'path':str(gp),'sha256':sha(gp),'id':sid})
 for bid in row['logical_bundle_ids']:
  p=src/'original-bundles'/(str(bid)+'.unity3d');q=dest/'original-bundles'/p.name
  if not q.exists():os.link(p,q)
  assert sha(p)==sha(q)
 for label in ['diagnostic','cycle']:shutil.copyfile(src/'requests'/(sid+'-'+label+'.json'),dest/'requests'/(sid+'-'+label+'.json'))
 runs.append(next(r for r in read(src/'batch.json')['runs'] if r['id']==sid));graph['union_bundle_ids'].extend(row['logical_bundle_ids'])
graph['union_bundle_ids']=sorted(set(graph['union_bundle_ids']));graph['union_bundle_count']=len(graph['union_bundle_ids']);gp=B/'复验R001_原对象引用闭包.json';assert not gp.exists();gp.write_text(json.dumps(graph,ensure_ascii=False,indent=2),encoding='utf-8')
frozen=E/'原生输入/ss_native10_v4_4545_0735'
for name in ['SsOriginalCapture.apk','png_probe.py']:os.link(frozen/name,dest/name)
shutil.copytree(frozen/'runtime-source',dest/'runtime-source');code=(frozen/'device_batch.py').read_text(encoding='utf-8-sig');old="(((False,'diagnostic'),) if batch.get('diagnostic_only') else ((False,'diagnostic'),(True,'cycle')))";assert old in code;code=code.replace(old,"(((True,'cycle'),) if batch.get('capture_only') else (((False,'diagnostic'),) if batch.get('diagnostic_only') else ((False,'diagnostic'),(True,'cycle'))))");(dest/'device_batch.py').write_text(code,encoding='utf-8')
identity=read(frozen/'input.json');identity.update(revision=dest.name,original_PPtr_closure=str(gp),original_PPtr_closure_sha256=sha(gp),retry_scope='Original full interval; only diagnostic single-frame orchestration precondition skipped. All native material, bindings, edges, timing and final pixel/visual gates retained. No source/host/time changes.');(dest/'input.json').write_text(json.dumps(identity,ensure_ascii=False,indent=2),encoding='utf-8');(dest/'batch.json').write_text(json.dumps({'runs':runs,'capture_only':True,'scope_manifest':str(A/'批量303_范围与进度.json')},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'input':str(dest),'ids':[r['id'] for r in runs],'bundles':graph['union_bundle_count'],'APK_unchanged':sha(dest/'SsOriginalCapture.apk')==identity['sha256']},ensure_ascii=False))
