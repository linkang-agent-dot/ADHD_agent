"""New immutable input for the one rejected pumpkin; keep the five passed appearances untouched."""
import json,hashlib,shutil,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
OLD=Path(r'D:\gamelab_cache\_awm\20261119\lwcity_v6-original-camera-batch')
ap=argparse.ArgumentParser();ap.add_argument('--revision',default='v7-pumpkin-bounds');ap.add_argument('--width',type=int,default=768);ap.add_argument('--height',type=int,default=1280);args=ap.parse_args()
assert args.revision.replace('-','').isalnum() and 256<=args.width<=4096 and 256<=args.height<=4096
NEW=OLD.parent/('lwcity_'+args.revision)
P=Path(r'D:\CompetitorRender\LWCity_20261119')
process=json.loads((P/'outputs/android-process-result.json').read_text(encoding='utf-8-sig'));assert process['exitCode']==0
assert not NEW.exists();(NEW/'requests').mkdir(parents=True)
batch=json.loads((OLD/'batch.json').read_text(encoding='utf-8'));batch['runs']=[r for r in batch['runs'] if r['id']=='10010'];batch.update(configuration_count=1,appearance_count=1,revision=args.revision,qualified=False)
cfg=json.loads((OLD/'requests/10010-cycle.json').read_text(encoding='utf-8'));cfg.update(fitParticleBounds=True,width=args.width,height=args.height)
(NEW/'original-bundles').mkdir()
for b in cfg['bundles']:shutil.copyfile(OLD/'original-bundles'/b['file'],NEW/'original-bundles'/b['file'])
for label,capture in [('diagnostic',False),('cycle',True)]:
    (NEW/'requests'/('10010-'+label+'.json')).write_text(json.dumps(dict(cfg,capture=capture,runId='10010-'+label),ensure_ascii=False,indent=2),encoding='utf-8')
shutil.copyfile(P/'outputs/LwCityOriginal.apk',NEW/'LwCityOriginal.apk')
for name in ['device_batch.py','png_probe.py']:shutil.copyfile(ROOT/'scripts/lw_city_original_preview'/name,NEW/name)
(NEW/'batch.json').write_text(json.dumps(batch,ensure_ascii=False,indent=2),encoding='utf-8')
identity={'revision':args.revision,'package':'com.tap4fun.lwcityoriginal','sha256':hashlib.sha256((NEW/'LwCityOriginal.apk').read_bytes()).hexdigest()}
(NEW/'input.json').write_text(json.dumps(identity),encoding='utf-8');print(json.dumps({'source':str(NEW),**identity}))
