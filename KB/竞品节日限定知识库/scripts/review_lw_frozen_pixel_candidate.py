"""Resolve a color-count flag by explicit visual/material evidence, using its own frozen APK/source."""
import argparse,hashlib,json,shutil,zipfile
from datetime import datetime
from pathlib import Path
from PIL import Image,ImageSequence
ap=argparse.ArgumentParser();ap.add_argument('--directory',type=Path,required=True);ap.add_argument('--runtime-archive',type=Path,required=True);ap.add_argument('--input',type=Path,required=True);ap.add_argument('--expected-magenta',type=int,required=True);ap.add_argument('--review',required=True);args=ap.parse_args()
root=Path(__file__).resolve().parent.parent;stage=root/'美术资产/交付暂存/A主城_20261119';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));write=lambda p,v:p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
dest=args.directory.resolve();assert dest.is_relative_to(stage.resolve()) and args.runtime_archive.resolve().is_relative_to(stage.resolve());m=read(dest/'manifest.json');assert m['appearance_count']==m['configuration_count']==1
app=m['appearances'][0];sid=app['id'];assert app['pixel_diagnostic_only'] and not app['qualified'] and not app.get('source_unassigned_material_diagnostic_only') and not app['ready_for_gallery']
assert app['max_exact_magenta_pixels']==args.expected_magenta>0 and app['max_foreground_edge_pixels']==0 and app['max_motion_pixels']>0
frozen=read(args.runtime_archive/'manifest.json');identity=read(args.input/'input.json');assert identity['sha256']==frozen['apk_sha256']
apk=Path(frozen['apk_preserved_in_immutable_input']);assert apk.is_file() and sha(apk)==frozen['apk_sha256']
for item in frozen['files']:assert sha(Path(item['archive']))==item['sha256']
assert sha(args.runtime_archive/'Unity.Timeline.dll')=='8adadcd12e74ed92b768ebda0839af6b838369910ab70c220825fb769787830d'
request=read(dest/'原证据'/sid/'capture_request.json');assert request==read(args.input/'requests'/(sid+'-cycle.json')) and request['expectedDirectors']==1
diagnostic=read(dest/'原证据'/sid/'diagnostic_probe.json');assert diagnostic['sourceCountsMatch'] and not diagnostic['loadErrors']
active=[s for s in diagnostic['materials'] if s['active'] and s['enabled']];assert active and all(s['supported'] and s['shader'] not in ['<missing>','Hidden/InternalErrorShader'] for s in active)
for key in ['cover','detail','mp4','original_frames']:
    item=app[key];assert sha(Path(item['path']))==item['sha256']
    if key in ['cover','detail']:
        with Image.open(item['path']) as gif:
            frames=[(f.info.get('duration',0),f.copy()) for f in ImageSequence.Iterator(gif)]
        assert len(frames)==item['frames'] and sum(t for t,_ in frames)==item['duration_ms']
assert app['cover']['bytes']<=3*1024**2 and app['cover']['duration_ms']<=6000
with zipfile.ZipFile(app['original_frames']['path']) as z:
    done=json.loads(z.read('done.json'));probe=json.loads(z.read('probe.json'));clock=[json.loads(s) for s in z.read('frames.jsonl').decode('utf-8').splitlines()]
assert done['capture_complete'] and not done['diagnosticOnly'] and probe['sourceCountsMatch'] and not probe['loadErrors'] and probe['timelinePlaying'] and probe['timelineWrap']=='Loop'
assert len(clock)==done['frames'] and abs(sum(r['duration_seconds'] for r in clock)-done['source_duration_seconds'])<.00001
assert max(abs(r['actual_engine_time']-r['time_seconds']) for r in clock)<.015
backup=dest/'manifest_颜色旗标复核前.json';assert not backup.exists();shutil.copyfile(dest/'manifest.json',backup)
review={'at':datetime.now().astimezone().isoformat(),'id':sid,'source_job':m['source_job'],'manual_review':args.review,'max_exact_magenta_pixels_preserved':args.expected_magenta,'active_diagnostic_materials_supported':len(active),'frozen_runtime':{'path':str(args.runtime_archive/'manifest.json'),'sha256':sha(args.runtime_archive/'manifest.json'),'apk_sha256':frozen['apk_sha256']},'native_material_gate_completed_whole_interval':True,'source_pixels_changed':False,'qualified':True,'ready_for_gallery':False,'leader_verdict':'pending'}
for row in m['records']+m['appearances']:
    row.update(qualified=True,pixel_diagnostic_only=False,original_pixel_count_flag=True,pixel_flag_review=review,self_visual_review=args.review,ready_for_gallery=False,leader_verdict='pending',frozen_runtime=review['frozen_runtime'])
    if 'gap' in row:row['gap']='原RGB颜色计数旗标已按原帧及实际材质证据复核，未见粉材质报错面，原像素保持；原URP全场景/后处理未重建；待leader审查。'
for row in m['records']:write(dest/'逐款JSON'/(row['id']+'.json'),row)
m.update(self_review='pass',leader_verdict='pending',ready_for_gallery=False);write(dest/'manifest.json',m);write(dest/'视觉核验.json',review)
print(json.dumps({'id':sid,'qualified':True,'leader_verdict':'pending','ready_for_gallery':False,'source_pixels_changed':False,'frozen_apk_sha256':frozen['apk_sha256']},ensure_ascii=False))
