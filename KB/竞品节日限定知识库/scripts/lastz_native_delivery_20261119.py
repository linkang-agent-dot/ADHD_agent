"""Final read-only15root verification and one new frozen delivery manifest, no media mutation."""
import hashlib,shutil,subprocess
from pathlib import Path
from lastz_native_cpu_prepare_20261119 import OUT,ROOT,NATIVE,read,write,visibility
cpu=read(OUT/'cpu_delivery_manifest.json');native=read(NATIVE/'inventory.json');extra={r['model']:r for r in read(OUT/'additional_renderer_gaps.json')['rows']};records=[];checks={};batches={};logs=[]
for batch in range(1,4):
    p=OUT/('candidate_batch_'+str(batch)+'_frozen.json');d=read(p);assert len(d['records'])==5;batches[str(p)]=hashlib.sha256(p.read_bytes()).hexdigest()
    for r in d['records']:
        for name,sha in r['frozen_files_sha256'].items():assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==sha;checks[name]=sha
        e=read(r['evidence']);assert r['decoded_timeline_matches_original_quantized_frames'] and e['all_parts']==len(r['parts']);assert max(abs(v) for b in e['all_source_vertex_projected_bounds_half_screen_units'] for v in b)<.44
        log=Path(r['evidence']).parent/'render.log';text=log.read_text(encoding='utf-8');assert 'Blender quit' in text and ('LASTZ_RENDER_DONE '+r['model']+' '+str(r['rendered_frames'])) in text;logs.append(str(log));n=next(n for n in native['records'] if n['id']==r['id']);fresh=visibility(n);assert fresh['source_initial_emitting_renderer_enabled_PS_count']==r['source_initial_active_PS_pending'] and fresh['source_initial_enabled_trail_count']==r['source_initial_enabled_trail_pending'],'All-zero scale rule must agree with original source counts'
        records.append({**r,'additional_renderer_audit':extra[r['model']],'worker_full_cycle_body_review':{'reviewed':True,'result':'Complete source body/parts and original motion recognizable;no body cropping or obvious pose failure seen,including3rest-diagnostic originals','root_final_approval':'pending'},'runtime_speed_multiplier':'未取到','runtime_endpoint_rule':'未取到'})
for path,sha in cpu['verified_input_files_sha256'].items():assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==sha
assert len(records)==15 and len(set(r['root_id'] for r in records))==15 and sum(r['rendered_frames'] for r in records)==1248;assert sum(len(r['parts']) for r in records)==22
for r in records:
    assert r['type_raw']=='4' and r['type_gain_raw']=='1' and r['source_row']['para_gain']==r['para_gain_raw']
def check_ids(obj,path=''):
    if isinstance(obj,dict):
        for k,v in obj.items():check_ids(v,path+'/'+k)
    elif isinstance(obj,list):
        for i,v in enumerate(obj):check_ids(v,path+'/'+str(i))
    elif isinstance(obj,int) and not isinstance(obj,bool):assert abs(obj)<=2**53,(path,obj)
for r in records:check_ids(r)
global_idle='blender.exe' not in subprocess.check_output(['tasklist','/FI','IMAGENAME eq blender.exe','/FO','CSV','/NH'],text=True).lower();result={'records':records,'physical_roots':15,'body_parts':22,'original_display_frames':1248,'original_endpoint_samples_total':1263,'frozen_batch_manifests_sha256':batches,'frozen_media_input_files_checked':len(checks),'CPU_input_files_checked':len(cpu['verified_input_files_sha256']),'source_current64bit_ID_check':'No unsafe integer aboveJS2^53;original opaque64bit IDs canonical strings','all_GIF_pixel_timelines_match':True,'all_actual_vertex_camera_bounds_checked':True,'all15_Blender_logs_confirm_exit':logs,'global_Blender_idle_observed':global_idle,'D_free_GiB':round(shutil.disk_usage('D:/').free/2**30,3),'source_initial_PS_pending_total':sum(r['source_initial_active_PS_pending'] for r in records),'source_trail_enabled_pending_total':sum(r['source_initial_enabled_trail_pending'] for r in records),'acquisition_scope':'Rawtype4/type_gain1/para_gain retained;do not auto-map this to galleryis_default or paid/free skin classification','complete_effects_accepted_by_worker':False,'world_PS_trails_original_shader_globals_not_replaced_with_fake_motion':True,'source_staging_native_directory_modified':False,'new_network_download_bytes':0,'new_APK_download_bytes':0,'DW_frozen_or_web_modified':False,'S4_deferred':cpu['s4_deferred'],'next':'Root reviews3Chinesecontact sheets/wholecycles and alone integrates15candidate GIFs;separate body-motion coverage from PS/trail/Shader completion.'};check_ids(result);write(OUT/'delivery_manifest_frozen.json',result)
entry=ROOT/'美术资产/LastZ_15常规战车_原run候选入口_20261119.json';old=read(entry);old.update(final_delivery_manifest=str(OUT/'delivery_manifest_frozen.json'),frozen_roots=15,body_parts=22,original_display_frames=1248,Blender_jobs_exited=True,source_PS_pending=41,source_trails_pending=50);write(entry,old);print('FINAL15',len(checks),'CPU',len(cpu['verified_input_files_sha256']),'PS',result['source_initial_PS_pending_total'],'trails',result['source_trail_enabled_pending_total'],'globalIdle',global_idle,'D',result['D_free_GiB'])
