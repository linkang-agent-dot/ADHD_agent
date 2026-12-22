"""Read/freeze current5-root LastZ delivery evidence, no source/media rewrite."""
import hashlib,sys
from pathlib import Path
from lastz_native_cpu_prepare_20261119 import OUT,ROOT,read,write
batch=int(sys.argv[1]);p=OUT/('candidate_batch_'+str(batch)+'_frozen.json');d=read(p);assert len(d['records'])==5;checks={}
for r in d['records']:
    for name,sha in r['frozen_files_sha256'].items():assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==sha;checks[name]=sha
e={'batch':batch,'manifest':str(p),'manifest_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'contact_sheet':d['contact_sheet'],'checked_frozen_files':len(checks),'verified_files_sha256':checks,'models':[r['model'] for r in d['records']],'original_display_frames':sum(r['rendered_frames'] for r in d['records']),'all_GIF_pixel_timelines_match':all(r['decoded_timeline_matches_original_quantized_frames'] for r in d['records']),'human_scope':'worker reviewed each full-frame sheet for body/pose/cropping only;root owns final visual approval','complete_effects_claimed':False};write(OUT/('batch_'+str(batch)+'_verification.json'),e)
batches=[]
for n in range(1,4):
    q=OUT/('candidate_batch_'+str(n)+'_frozen.json')
    if q.is_file():batches.append({'batch':n,'manifest':str(q),'contact_sheet':read(q)['contact_sheet'],'roots':5})
write(ROOT/'美术资产/LastZ_15常规战车_原run候选入口_20261119.json',{'cpu_source_manifest':str(OUT/'cpu_delivery_manifest.json'),'current_candidate_manifest':str(OUT/'candidate_manifest_native_r1.json'),'frozen_batches':batches,'frozen_roots':len(batches)*5,'target_roots':15,'source_level':'原行军动作还原 GIF','type_and_acquisition':'Rawtype4/type_gain1/para_gain preserved;free/paid interpretation not inferred','complete_effects_accepted':False,'web_modified':False});print('SNAPSHOT',batch,len(checks),e['original_display_frames'])
