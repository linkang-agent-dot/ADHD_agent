"""Review a cover-only recrop against its frozen original native runtime, never the current host."""
import argparse,hashlib,json
from datetime import datetime
from pathlib import Path
from PIL import Image,ImageSequence
ap=argparse.ArgumentParser();ap.add_argument('--directory',required=True,type=Path);ap.add_argument('--id',required=True);ap.add_argument('--review',required=True);args=ap.parse_args()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));write=lambda p,v:p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
dest=args.directory;m=read(dest/'manifest.json');sid=args.id;a=next(a for a in m['appearances'] if a['id']==sid);rows=[r for r in m['records'] if r['appearance_id']==sid]
assert rows and not any(r['ready_for_gallery'] for r in rows)
crop=a['cover_window_crop_proof'];assert crop['all_window_foreground_contained'] and crop['uniform_crop_for_all_frames'] and crop['source_frames']==72
reviewpath=dest/('视觉核验_'+sid+'.json');old=read(reviewpath);assert old['leader_rejected'] and old['source_job']==m['source_job']
old_snapshot=dest/('视觉核验_'+sid+'_'+a['reframing_candidate_revision']+'前.json');assert old_snapshot.read_bytes()==reviewpath.read_bytes()
archive=dest/'原证据/original_runtime';origins=read(archive/'timeline_host_origins.json');version=next(v for v in origins['upstream_revisions'] if v['revision']==origins['current_revision'])
assert sha(archive/'LwTimelinePlayer.cs')==version['our_timeline_sha256'] and sha(archive/'Unity.Timeline.dll')=='8adadcd12e74ed92b768ebda0839af6b838369910ab70c220825fb769787830d'
assert any(e['id']==sid and e['job']==m['source_job'] for e in origins['current_revision_verified_captures'])
for t in version.get('original_types',[]):assert sha(archive/Path(t['runtime_path']).name)==t['source_sha256']
assert read(archive/'build-result.json')=={'result':'Succeeded','errors':0}
prior={r['media']:r for r in old['media_checks']};checks=[]
for key in ['cover','detail','mp4','original_frames']:
    media=a[key];p=Path(media['path']);assert sha(p)==media['sha256']
    if key!='cover':assert media['sha256']==prior[key]['sha256']
    if key in ['cover','detail']:
        with Image.open(p) as im:
            duration=sum(f.info['duration'] for f in ImageSequence.Iterator(im));assert duration==media['duration_ms'] and im.n_frames==media['frames']
    checks.append({'media':key,'path':str(p),'sha256':media['sha256']})
assert a['cover']['bytes']<=3*1024**2 and a['cover']['duration_ms']<=6000
review={'at':datetime.now().astimezone().isoformat(),'id':sid,'source_job':m['source_job'],'manual_review':args.review,'warning':'','media_checks':checks,'leader_verdict':'pending','ready_for_gallery':False,'postprocess_only_reframe':True,'original_native_media_SHA_unchanged':True,'previous_rejected_review':str(old_snapshot),'previous_rejected_review_sha256':sha(old_snapshot),'archived_original_runtime_revision':version['revision'],'archived_original_host_sha256':sha(archive/'LwTimelinePlayer.cs'),'source_runtime_not_replaced_by_current_project':True,'cover_window_crop_proof':crop}
for row in rows+[a]:
    row['previous_leader_rejection']={'reason':row.pop('leader_rejection_reason',None),'receipt':row.pop('leader_acceptance_receipt',None)}
    row.update(qualified=True,ready_for_gallery=False,leader_verdict='pending',self_visual_review=args.review,visual_warning='',gallery_warning='',needs_reframing=False,postprocess_only_reframe=True)
for row in rows:write(dest/'逐款JSON'/(row['id']+'.json'),row)
m.update(self_review='pass' if all(a['qualified'] for a in m['appearances']) else 'partial',leader_verdict='partial' if any(r['ready_for_gallery'] for r in m['records']) else 'pending',ready_for_gallery=False)
write(dest/'manifest.json',m);write(reviewpath,review)
print(json.dumps({'id':sid,'self_review':'pass','leader':'pending','cover':a['cover'],'original_native_source_retained':True,'archived_revision':version['revision']},ensure_ascii=False))
