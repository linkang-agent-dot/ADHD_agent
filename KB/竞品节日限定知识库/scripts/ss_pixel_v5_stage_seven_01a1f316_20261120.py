"""Stage only the seven visually held owned native roots, with the frozen V5 camera host."""
import json,hashlib,os,shutil
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');B=E/'批量303';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();scope=set(read(A/'分工对齐_0952.json')['own_front157_plus_retained37_excluding_approved_ids']);frozen=E/'原生输入/ss_pixel1472_v5_1015';base=read(frozen/'input.json')
groups={'P01':[('002','29201288'),('002','29201388'),('004','29201052')],'P02':[('004','29201189'),('004','29201190')],'P03':[('003','29201668'),('003','29201669')]}
for group,chosen in groups.items():
 D=E/'原生输入'/('ss_pixel'+group+'_v5_1030');assert not D.exists();D.mkdir();(D/'requests').mkdir();(D/'original-bundles').mkdir();records=[];bids=set();runs=[];sources=[]
 for sourcegroup,sid in chosen:
  assert sid in scope;src=E/'原生输入'/('ss_bulk_'+sourcegroup+'_v4');ident=read(src/'input.json');gp=Path(ident['original_PPtr_closure']);assert sha(gp)==ident['original_PPtr_closure_sha256'];row=next(r for r in read(gp)['records'] if r['id']==sid);assert row['all_original_PPtrs_resolved'] and not row['unsupported_MonoBehaviour'];records.append(row);bids.update(row['logical_bundle_ids']);sources.append({'id':sid,'graph':str(gp),'sha256':sha(gp)})
  for bid in row['logical_bundle_ids']:
   p=src/'original-bundles'/(str(bid)+'.unity3d');q=D/'original-bundles'/p.name
   if not q.exists():os.link(p,q)
   assert sha(p)==sha(q)
  for label in ['diagnostic','cycle']:
   cfg=read(src/'requests'/(sid+'-'+label+'.json'));cfg['pixelFit']=True;(D/'requests'/(sid+'-'+label+'.json')).write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf-8')
  runs.append(next(r for r in read(src/'batch.json')['runs'] if r['id']==sid))
 graph={'records':records,'union_bundle_ids':sorted(bids),'union_bundle_count':len(bids),'source_graphs':sources,'original_sources_modified':False};gp=B/('像素取景'+group+'_原对象引用闭包.json');assert not gp.exists();gp.write_text(json.dumps(graph,ensure_ascii=False,indent=2),encoding='utf-8')
 for n in ['SsOriginalCapture.apk','device_batch.py','png_probe.py']:shutil.copyfile(frozen/n,D/n)
 shutil.copytree(frozen/'runtime-source',D/'runtime-source');identity=json.loads(json.dumps(base));identity.update(revision=D.name,original_PPtr_closure=str(gp),original_PPtr_closure_sha256=sha(gp));(D/'input.json').write_text(json.dumps(identity,ensure_ascii=False,indent=2),encoding='utf-8');(D/'batch.json').write_text(json.dumps({'runs':runs,'capture_only':True,'scope_manifest':str(A/'本窗193_范围与进度.json')},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'group':group,'input':str(D),'ids':[r['id'] for r in runs],'seconds':[r['seconds'] for r in runs]},ensure_ascii=False))
