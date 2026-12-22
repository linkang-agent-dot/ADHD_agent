"""Fresh immutable-file verification and frozen-builder write-guard check."""
from datetime import datetime
from dw_multirig_batch_20261119 import OUT,read,write,sha
from dw_multirig_source_revision_20261119 import REV,build

checks=[]
manifests=sorted(REV.glob('candidate_batch_source_r2*frozen*.json'))
for manifest in [OUT/'candidate_batch_3_review_20261119.json',*manifests]:
    data=read(manifest)
    for record in data['records']:
        for path,digest in record['frozen_files_sha256'].items():assert sha(path)==digest,path;checks.append(path)
    if data.get('contact_sheet_sha256'):assert sha(data['contact_sheet'])==data['contact_sheet_sha256']
frozen={'records':[r for p in manifests for r in read(p)['records']]};models=[r['model'] for r in frozen['records']]
for model in models:
    try:build(model)
    except AssertionError as error:assert 'Frozen source_r2 model' in str(error)
    else:raise AssertionError('Frozen builder should refuse to rewrite')
proof=[]
for r in frozen['records']:
    e=read(r['evidence']);assert len(e['source_coordinate_checks'])==3;proof.append({'model':r['model'],'source_import_bounds_absolute_max_error':max(p['absolute_bounds_max_error'] for p in e['source_coordinate_checks']),'rendered_mesh_count':len(e['rendered_mesh_names']),'original_body_frames':e['source_body_frames'],'demonstration_frames':e['demonstration_frames'],'gif_10ms_timeline_verified':r['decoded_10ms_timeline_matches_rendered_original_frames']})
target=REV/'verification_all_source_r2_frozen_20261119.json';write(target,{'verified_at':datetime.now().astimezone().isoformat(),'frozen_files_checked':len(checks),'SHA_all_PASS':True,'all_frozen_models_write_guard_PASS':True,'frozen_source_r2_models':len(models),'source_import_checks':proof,'does_not_include_native_game_Shader_FX_equivalence':True})
print('FROZEN_VERIFY_PASS',len(checks),proof)
