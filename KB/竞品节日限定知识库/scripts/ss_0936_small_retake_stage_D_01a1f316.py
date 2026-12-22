"""Retake only two rejected roots with the unchanged, generic no-script V5 APK."""
import argparse,hashlib,json,shutil
from pathlib import Path
from ss_scope_guard_01a1f316_20261120 import validate_ids
ap=argparse.ArgumentParser();ap.add_argument('--revision',required=True);a=ap.parse_args()
assert a.revision.isascii() and a.revision.replace('_','').isalnum()
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');D=Path('D:/CompetitorRender/SSCity_01a1f316_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
write=lambda p,x:p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
ids=['29201248','29201659'];scope=validate_ids(ids)
assert shutil.disk_usage('D:/').free>=6*2**30
host=E/'原生输入/ss_pixel1472_v5_1015';src=E/'原生输入/ss_bulk_003_v4'
oldproof=E/'宿主源码/v5_冻结宿主.json';proof=read(oldproof);base=read(host/'input.json')
assert proof['build_succeeded'] and proof['preview_only_change']
assert sha(host/'SsOriginalCapture.apk')==proof['APK_sha256']==base['sha256']
runtime=(host/'runtime-source/SsNativePlayer.cs').read_text(encoding='utf-8-sig')
assert 'cfg.width>1536' in runtime and 'actor.GetComponentsInChildren<MonoBehaviour>(true).Length!=0' in runtime
dest=D/'原生输入'/a.revision;assert not dest.exists()
ident=read(src/'input.json');gp=Path(ident['original_PPtr_closure']);assert sha(gp)==ident['original_PPtr_closure_sha256']
rows=[next(r for r in read(gp)['records'] if r['id']==sid) for sid in ids]
assert all(r['all_original_PPtrs_resolved'] and not r['unsupported_MonoBehaviour'] for r in rows)
bids=sorted({bid for row in rows for bid in row['logical_bundle_ids']})
required=sum((src/'original-bundles'/f'{bid}.unity3d').stat().st_size for bid in bids)+(host/'SsOriginalCapture.apk').stat().st_size
assert shutil.disk_usage('D:/').free-required>=5*2**30
dest.mkdir();(dest/'requests').mkdir();(dest/'original-bundles').mkdir()
for bid in bids:shutil.copyfile(src/'original-bundles'/f'{bid}.unity3d',dest/'original-bundles'/f'{bid}.unity3d')
runs=[]
for sid in ids:
 for label in ['diagnostic','cycle']:
  cfg=read(src/'requests'/f'{sid}-{label}.json');cfg.update(pixelFit=True,width=1536,height=1536)
  for b in cfg['bundles']:assert sha(dest/'original-bundles'/b['file'])==b['sha256']
  write(dest/'requests'/f'{sid}-{label}.json',cfg)
 runs.append(next(r for r in read(src/'batch.json')['runs'] if r['id']==sid))
for n in ['SsOriginalCapture.apk','device_batch.py','png_probe.py']:shutil.copyfile(host/n,dest/n)
shutil.copytree(host/'runtime-source',dest/'runtime-source')
files={x['copy']:x['sha256'] for x in base['source_snapshot']}
for n,h in files.items():assert sha(dest/n)==h
worker=dest/'device_batch.py';code=worker.read_text(encoding='utf-8-sig')
anchor="receipt['df_before']=text('shell','df','-k','/data');"
assert code.count(anchor)==1
code=code.replace(anchor,anchor+"assert int(receipt['df_before'].splitlines()[-1].split()[3])*1024>=2*2**30,'Device /data below2GiB';")
worker.write_text(code,encoding='utf-8')
graph=dest/'original-closure.json';write(graph,{'records':rows,'union_bundle_ids':bids,'union_bundle_count':len(bids),'source_graph':str(gp),'source_graph_sha256':sha(gp),'original_sources_modified':False})
f=D/'宿主源码'/f'{a.revision}_frozen.json';f.parent.mkdir(exist_ok=True);assert not f.exists()
write(f,{'APK_SHA256':sha(dest/'SsOriginalCapture.apk'),'claimed_ids':ids,'scope_meaning':'bounded reuse scope, not an APK ID whitelist','generic_runtime':'unchanged V5; no MonoBehaviour/Director; original component counts verified at runtime','original_frozen_manifest':str(oldproof),'original_frozen_manifest_sha256':sha(oldproof),'runtime_source_files':files,'new_build':False,'leader_approval_inherited':False})
base.update(revision=a.revision,ids=ids,frozen_host_manifest=str(f),runtime_source_files=files,original_PPtr_closure=str(graph),original_PPtr_closure_sha256=sha(graph),retry_scope=ids,camera_preview='V5 pixelFit at1536; original22.3667s/fps12/camera45,45 unchanged; no source content modification',worker_sha256=sha(worker),scope_check=scope)
write(dest/'input.json',base);write(dest/'batch.json',{'runs':runs,'capture_only':True,'scope_check':scope})
print(json.dumps({'input':str(dest),'ids':ids,'bundle_count':len(bids),'source_bytes':required,'APK_SHA256':base['sha256'],'full_seconds':[x['seconds'] for x in runs],'D_free_GiB':round(shutil.disk_usage('D:/').free/2**30,3)},ensure_ascii=False))
