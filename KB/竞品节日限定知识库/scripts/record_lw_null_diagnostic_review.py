"""Freeze a reviewed original-null-slot diagnostic without granting qualification."""
import argparse,hashlib,json,zipfile
from datetime import datetime
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--directories',nargs='+',required=True);ap.add_argument('--runtime-archive',required=True);ap.add_argument('--review',required=True);args=ap.parse_args()
stage=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();write=lambda p,v:p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
archive=stage/args.runtime_archive;frozen=read(archive/'manifest.json');assert archive.resolve().is_relative_to(stage.resolve())
for item in frozen['files']:assert sha(Path(item['archive']))==item['sha256']
for name in args.directories:
    dest=stage/name;assert dest.resolve().is_relative_to(stage.resolve());m=read(dest/'manifest.json');assert m['appearance_count']==m['configuration_count']==1
    app=m['appearances'][0];row=m['records'][0];sid=row['id'];assert app['source_unassigned_material_diagnostic_only'] and not app['qualified'] and not row['ready_for_gallery']
    for key in ['cover','detail','mp4','original_frames']:assert sha(Path(app[key]['path']))==app[key]['sha256']
    assert app['cover']['bytes']<=3*1024**2 and app['cover']['duration_ms']<=6000 and app['max_foreground_edge_pixels']==0 and app['max_exact_magenta_pixels']==0
    source=read(dest/'原证据'/sid/'capture_request.json');p=Path(source['sourceUnassignedMaterialProof']['path']);assert sha(p)==source['sourceUnassignedMaterialProof']['sha256']
    jobs=read(stage/'LW_前半_在途作业.json')['jobs'];job=next(j for j in jobs if j['id']==m['source_job']);identity=read(Path(job['input'])/'input.json');assert identity['sha256']==frozen['apk_sha256']
    with zipfile.ZipFile(app['original_frames']['path']) as z:
        done=json.loads(z.read('done.json'));frames=[json.loads(s) for s in z.read('frames.jsonl').decode('utf-8').splitlines()]
    assert done['diagnosticOnly'] and done['capture_complete'] and len(frames)==done['frames']
    observations=[s for f in frames for s in f['originalUnassignedMaterialStates']];assert all(s['shader']=='<none>' and not s['supported'] for s in observations)
    review={'at':datetime.now().astimezone().isoformat(),'kind':'diagnostic_only_not_qualified','id':sid,'source_job':m['source_job'],'manual_review':args.review,'native_source_interval_seconds':done['source_duration_seconds'],'frames':len(frames),'original_unassigned_material_proof':source['sourceUnassignedMaterialProof'],'original_slot_active_samples':sum(s['active'] for s in observations),'original_slot_max_live_particles':max(s['particles'] for s in observations),'frozen_runtime':{'path':str(archive/'manifest.json'),'sha256':sha(archive/'manifest.json'),'apk_sha256':frozen['apk_sha256']},'qualified':False,'ready_for_gallery':False,'pending':'Explicit exact-ID G5 judgement; no material replacement or renderer disabling.'}
    write(dest/'诊断视觉核验.json',review)
    for r in [app,row]:r.update(diagnostic_visual_review=args.review,diagnostic_review=str(dest/'诊断视觉核验.json'),frozen_runtime=review['frozen_runtime'],qualified=False,ready_for_gallery=False)
    write(dest/'逐款JSON'/(sid+'.json'),row);write(dest/'manifest.json',m);print(json.dumps({'id':sid,'qualified':False,'review':str(dest/'诊断视觉核验.json')},ensure_ascii=False))
