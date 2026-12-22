"""Stage first reviewed native emitter cycle candidate, never an official game APK."""
import json,hashlib,shutil,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119');PROJECT=Path(r'D:\CompetitorRender\LWCity_20261119')
ap=argparse.ArgumentParser();ap.add_argument('--revision',required=True);args=ap.parse_args();assert args.revision.replace('-','').replace('_','').isalnum()
OUT=Path(r'D:\gamelab_cache\_awm\20261119')/('lwcity_'+args.revision);assert not OUT.exists(),OUT;OUT.mkdir(parents=True)
build=json.loads((PROJECT/'outputs/build-result.json').read_text(encoding='utf-8'));assert build['result']=='Succeeded' and build['errors']==0
for name in ['device_cycle.py','png_probe.py']:shutil.copyfile(ROOT/'scripts/lw_city_original_preview'/name,OUT/name)
apk=OUT/'LwCityOriginal.apk';shutil.copyfile(PROJECT/'outputs/LwCityOriginal.apk',apk)
(OUT/'input.json').write_text(json.dumps({'sha256':hashlib.sha256(apk.read_bytes()).hexdigest(),'package':'com.tap4fun.lwcityoriginal','revision':args.revision}),encoding='utf-8')
cfg=json.loads((PROJECT/'Assets/StreamingAssets/lw-original/config.json').read_text(encoding='utf-8'));support=json.loads((BASE/'night/10007_runtime_support.json').read_text(encoding='utf-8'))
primary=support['lods'][0];assert primary['particlePath']==primary['objectPath'];emitter=next(p for p in support['particles'] if p['path']==primary['particlePath']);assert emitter['name']=='VFX_moguwu' and emitter['length']==5 and emitter['loop']
cfg.update(capture=True,lods=support['lods'],primaryParticlePath=primary['particlePath'],originalScripts=support['scripts'])
(OUT/'capture_request.json').write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding='utf-8')
proof={'source':str(OUT),'apk_sha256':hashlib.sha256(apk.read_bytes()).hexdigest(),'source_primary_emitter':emitter,'source_root_path_id':support['rootPathId'],
       'scope':'first native primary-emitter loop candidate; original attached PS run natively; no final-game environment or random-pixel phase-loop assertion','original_render_pipeline_asset_recreated':False,'shader_filter_tag_aligned':True}
(BASE/('night/'+args.revision+'_submission_inputs.json')).write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(proof,ensure_ascii=False))
