"""Separate6s near covers for existing1135/1279; retain their frozen full media unchanged."""
import json,hashlib,os,shutil
from pathlib import Path
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');S=Path(__file__).resolve().parent;D=S.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
host=E/'原生输入/ss_back_fx1595_cover3_r11';source=E/'原生输入/ss_back_zero5a_r10';out=E/'原生输入/ss_back_sixth_cover2_r11';assert not out.exists();out.mkdir();(out/'requests').mkdir();(out/'original-bundles').mkdir()
for n in ['SsOriginalCapture.apk','device_batch.py','png_probe.py','semantic-source.json']:shutil.copyfile(host/n,out/n)
shutil.copytree(host/'runtime-source',out/'runtime-source');full_manifest=D/'报审_当前91第六批10款_1727/manifest.json';m=read(full_manifest);assert sha(full_manifest)=='4c423abe1055a42d84d374688081230732f053cbab517db5b604b9e413321ec6'
identity=read(source/'input.json');gp=Path(identity['original_PPtr_closure']);assert sha(gp)==identity['original_PPtr_closure_sha256'];g=read(gp);ids=['29201135','29201279'];runs=[];bundles={};graph=[]
for sid in ids:
 rec=next(r for r in m['records'] if r['id']==sid);gr=next(r for r in g['records'] if r['id']==sid);assert gr['object_type_counts'].get('MonoBehaviour',0)==0;graph.append(gr)
 full={'native_job':rec['source_native_job'],'encode_job':rec['source_encode_job'],'native_input':rec['source_native_input'],'encoded_manifest':str(full_manifest),'encoded_manifest_sha256':sha(full_manifest),'full_interval_seconds':rec['native_interval_seconds'],'full_native_frames':rec['frames'],'detail_media':{k:rec[k] for k in ['detail','mp4','original_frames']},'prior_record_combined_media_sha256':rec['combined_media_sha256'],'operation':'cover_update_only_no_new_qualification'}
 for k,info in full['detail_media'].items():assert Path(info['path']).is_file() and sha(Path(info['path']))==info['sha256']
 old=next(r for r in read(source/'batch.json')['runs'] if r['id']==sid);runs.append(dict(old,seconds=6,purpose='cover_only_6s_original_speed_not_full_cycle',full_details_source=full,original_full_interval_required_seconds=rec['native_interval_seconds']))
 for label in ['diagnostic','cycle']:
  cfg=read(source/'requests'/(sid+'-'+label+'.json'));assert cfg['rootPath']==gr['resource_key'];cfg.update(seconds=6 if label=='cycle' else 3,evidencePurpose='cover_only_6s_original_speed_not_full_cycle',full_interval_original_request_seconds=rec['native_interval_seconds'],full_details_source=full)
  (out/'requests'/(sid+'-'+label+'.json')).write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf-8')
  for b in cfg['bundles']:
   src=source/'original-bundles'/b['file'];assert sha(src)==b['sha256'];p=out/'original-bundles'/b['file']
   if not p.exists():os.link(src,p)
   else:assert sha(p)==b['sha256']
   bundles[b['file']]=b
gp=out/'original_object_closure.json';gp.write_text(json.dumps({'records':graph,'all_original_PPtrs_resolved':True,'source_graph':identity['original_PPtr_closure'],'source_graph_sha256':identity['original_PPtr_closure_sha256'],'union_bundle_count':len(bundles),'union_bundle_ids':sorted(int(n.split('.')[0]) for n in bundles),'union_bundle_bytes':sum((out/'original-bundles'/n).stat().st_size for n in bundles),'source_scripts_removed':False},ensure_ascii=False,indent=2),encoding='utf-8')
sp=out/'zero_original_scripts.json';sp.write_text(json.dumps({'records':[{'id':sid,'original_scripts':[],'all_reachable_source_scripts_accounted':True} for sid in ids],'source_scripts_removed':False}),encoding='utf-8')
i=read(host/'input.json');i.update(revision=out.name,source_roots={sid:{'parent_input':str(source),'parent_input_sha256':sha(source/'input.json')} for sid in ids},original_PPtr_closure=str(gp),original_PPtr_closure_sha256=sha(gp),original_script_closure=str(sp),original_script_closure_sha256=sha(sp),semantic_source=str(out/'semantic-source.json'),semantic_source_sha256=sha(out/'semantic-source.json'),authority='Original resource capture authority; existing self-reviewed1135/1279 cover replacement only, no new configuration/approval count.',source_scripts_removed=False);(out/'input.json').write_text(json.dumps(i,ensure_ascii=False,indent=2),encoding='utf-8');(out/'batch.json').write_text(json.dumps({'runs':runs,'scope':'Two separate6s covers, not full details. Prior frozen sixth batch remains unchanged, new count0.'},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'input':str(out),'ids':ids,'bundles':len(bundles),'new_qualification_count':0},ensure_ascii=False))
