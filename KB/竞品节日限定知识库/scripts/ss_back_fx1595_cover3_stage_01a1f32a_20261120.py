"""One original full root plus three separately labelled6s near covers; no source edits."""
import json,hashlib,os,shutil
from pathlib import Path
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');S=Path(__file__).resolve().parent;D=S.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
host=E/'原生输入/ss_back_fx1595_r11';zero=E/'原生输入/ss_back_zero5b_r10';out=E/'原生输入/ss_back_fx1595_cover3_r11';assert not out.exists();assert shutil.disk_usage('D:/').free>=5*2**30 and shutil.disk_usage('E:/').free>=3*2**30
out.mkdir();(out/'requests').mkdir();(out/'original-bundles').mkdir()
for n in ['SsOriginalCapture.apk','device_batch.py','png_probe.py','semantic-source.json']:shutil.copyfile(host/n,out/n)
shutil.copytree(host/'runtime-source',out/'runtime-source')
p=out/'device_batch.py';s=p.read_text(encoding='utf-8');old="raw=call('exec-out','run-as',PKG,'tar','-C',ROOT+'/output/'+runid,'-cf','-','.').stdout";assert s.count(old)==1;p.write_text(s.replace(old,"raw=call('exec-out','run-as',PKG,'tar','-C',ROOT+'/output/'+runid,'-cf','-','.',timeout=900).stdout"),encoding='utf-8')
ids=['29201595','29201363','29201368','29201378'];scope={r['id']:r for r in read(D/'范围与进度.json')['records']};assert all(not scope[sid].get('delegated_to') and not scope[sid]['qualified'] for sid in ids)
jobs=read(D/'作业.json')['jobs'];runs=[];graphs=[];source_graphs=[];source_roots={};bundles={};scripts=[]
for sid in ids:
 source=host if sid=='29201595' else zero;identity=read(source/'input.json');gp=Path(identity['original_PPtr_closure']);assert sha(gp)==identity['original_PPtr_closure_sha256'];g=next(r for r in read(gp)['records'] if r['id']==sid);assert g['all_original_PPtrs_resolved'];graphs.append(g);source_graphs.append({'id':sid,'source':str(gp),'sha256':sha(gp)})
 run=next(r for r in read(source/'batch.json')['runs'] if r['id']==sid);full=None
 if sid!='29201595':
  j=jobs['own_zero1363_palettefixed' if sid=='29201363' else 'own_zero5b_r10_r52_retry'];mp=E/'导出作业'/j['encode_job']/'out/manifest.json';record=next(r for r in read(mp)['records'] if r['id']==sid);assert record['frames']>72 and record['native_interval_seconds']>6
  full={'native_job':j['native_job'],'encode_job':j['encode_job'],'native_input':j['native_input'],'encoded_manifest':str(mp),'encoded_manifest_sha256':sha(mp),'full_interval_seconds':record['native_interval_seconds'],'full_native_frames':record['frames'],'detail_media':{k:record[k] for k in ['detail','mp4','original_frames']}}
  run=dict(run,seconds=6,purpose='cover_only_6s_original_speed_not_full_cycle',original_full_interval_required_seconds=record['native_interval_seconds'],full_details_source=full)
 runs.append(run)
 for label in ['diagnostic','cycle']:
  cfg=read(source/'requests'/(sid+'-'+label+'.json'));assert cfg['rootPath']==g['resource_key']
  if full:cfg.update(seconds=6 if label=='cycle' else 3,evidencePurpose='cover_only_6s_original_speed_not_full_cycle',full_interval_original_request_seconds=full['full_interval_seconds'],full_details_source=full)
  (out/'requests'/(sid+'-'+label+'.json')).write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf-8')
  for b in cfg['bundles']:
   src=source/'original-bundles'/b['file'];assert sha(src)==b['sha256'];target=out/'original-bundles'/b['file']
   if target.exists():assert sha(target)==b['sha256']
   else:os.link(src,target)
   bundles[b['file']]=b
 source_roots[sid]={'parent_input':str(source),'parent_input_sha256':sha(source/'input.json'),'original_cycle_request_sha256':sha(source/'requests'/(sid+'-cycle.json'))}
 if sid=='29201595':scripts.extend(read(Path(identity['original_script_closure']))['records'])
 else:assert g['object_type_counts'].get('MonoBehaviour',0)==0;scripts.append({'id':sid,'original_scripts':[],'all_reachable_source_scripts_accounted':True,'original_source_bytes_unchanged':True})
gp=out/'original_object_closure.json';gp.write_text(json.dumps({'records':graphs,'source_graphs':source_graphs,'all_original_PPtrs_resolved':True,'union_bundle_count':len(bundles),'union_bundle_ids':sorted(int(n.split('.')[0]) for n in bundles),'union_bundle_bytes':sum((out/'original-bundles'/n).stat().st_size for n in bundles),'source_scripts_removed':False},ensure_ascii=False,indent=2),encoding='utf-8')
sp=out/'original_script_closure.json';sp.write_text(json.dumps({'records':scripts,'source_scripts_removed':False,'qualification':False},ensure_ascii=False,indent=2),encoding='utf-8')
identity=read(host/'input.json');identity.update(revision=out.name,sha256=sha(out/'SsOriginalCapture.apk'),original_PPtr_closure=str(gp),original_PPtr_closure_sha256=sha(gp),original_script_closure=str(sp),original_script_closure_sha256=sha(sp),source_roots=source_roots,semantic_source=str(out/'semantic-source.json'),semantic_source_sha256=sha(out/'semantic-source.json'),scope_note='1595 full45.3667s original interval;1363/1368/1378 separate first6s near covers. Their original full R10 details remain authoritative and bound by SHA. Same exact original resources/default states/speed, different fixed framing and take; no6s full-cycle claim. Transport-only tar timeout900, rendering methods unchanged.',new_qualification_count=0)
(out/'input.json').write_text(json.dumps(identity,ensure_ascii=False,indent=2),encoding='utf-8');(out/'batch.json').write_text(json.dumps({'runs':runs,'scope':'Retained31 exact roots. One full capture, three cover-only captures require existing full details. No source/clip speed changes.'},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'input':str(out),'ids':ids,'seconds':[r['seconds'] for r in runs],'bundles':len(bundles)},ensure_ascii=False))
