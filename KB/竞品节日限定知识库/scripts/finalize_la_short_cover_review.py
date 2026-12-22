"""Freeze source-exact short cover candidates; full-cycle exception remains explicit."""
import json,hashlib,zipfile
from pathlib import Path
from datetime import datetime
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent;STAGE=ROOT/'美术资产/交付暂存/A主城_20261119'
source=STAGE/'manifest_LA6秒封面_候选.json';d=json.loads(source.read_text(encoding='utf-8'));protected={'last_asylum-skin-'+i for i in ['1002','1005','1013','1017']}
OUT=STAGE/'LA封面_6秒_3MiB';checks=json.loads((OUT/'validation.json').read_text(encoding='utf-8'));rows=[]
QA=[OUT/'逐款时序审查'/f'时序审查_{i:02}.png' for i in range(1,5)];assert all(p.is_file() for p in QA)
for r in d['records']:
    if r['game']!='Last Asylum':continue
    p=Path(r['media']);assert hashlib.sha256(p.read_bytes()).hexdigest()==r['media_sha256'] and p.stat().st_size<=3*2**20
    with Image.open(p) as im:
        duration=0
        for i in range(im.n_frames):im.seek(i);duration+=im.info['duration']
        assert duration<=6000 and im.size==(480,478)
    full=Path(r['original_lossless_crop_gif']['path']);assert hashlib.sha256(full.read_bytes()).hexdigest()==r['original_lossless_crop_gif']['sha256']
    r.update(ready_for_gallery=False,cover_acceptance='体积/时长/构图通过；节选替代完整周期尚待确认')
    r['quality'].update(executor_visual_pass=True,executor_size_duration_pass=True,executor_approved=False,full_original_cycle_approved=False,
        cover_excerpt_policy_pending=True,
        short_cover_visual_review={'reviewed_at':datetime.now().astimezone().isoformat(),'contact_sheet':d['contact_sheet'],'temporal_review_sheets':list(map(str,QA)),
            'checks':['12条逐款首/1/3/2/3/末帧均看过','城堡主体与原名称完整、无商店大块UI','动态可辨、原色/原速/原时序节选','不把端点相近当作完整原周期或无跳切证明']},
        gaps=['6秒片段未证明完整原周期，是否可作封面节选待确认；现有1002资源样板台账周期10.67秒','待leader审接触表并明确封面节选口径'])
    r['cover_excerpt']['existing_resource_reference_reported_cycle_seconds']=r['cover_excerpt'].pop('known_original_cycle_seconds')
    if r['key'] in protected:assert r['cover_update_policy']=='keep_existing_resource_gif' and not r['replace_existing_cover'] and r['gallery_slot']=='detail_reference_only'
    rows.append(r)
assert len(rows)==12
d.update(at=datetime.now().astimezone().isoformat(),status='12条6秒封面候选：大小/时长/构图通过；完整周期取舍待确认，未直接发布',
    complete_original_cycle_policy_pending=True,ready_for_gallery=False,latest_cover_manifest=True,
    review_note='用此清单审封面；旧50MB裁切版仅作详情。不得因容量通过冒称完整周期通过。',
    source_candidate_manifest=str(source),source_candidate_manifest_sha256=hashlib.sha256(source.read_bytes()).hexdigest())
target=STAGE/'manifest_LA封面6秒版.json';target.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
per=STAGE/'逐款JSON_LA封面6秒版';per.mkdir(exist_ok=True)
for r in d['records']:(per/(r['key']+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
archive=STAGE/'LA封面6秒_每款3MiB内_12条11外观.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
    for r in rows:z.write(r['media'],'GIF/'+Path(r['media']).name);z.write(per/(r['key']+'.json'),'JSON/'+r['key']+'.json')
    z.write(target,target.name);z.write(d['contact_sheet'],'LA封面6秒_12条接触表.png')
with zipfile.ZipFile(archive) as z:assert z.testzip() is None and sum(n.startswith('GIF/') for n in z.namelist())==12
result={'at':d['at'],'manifest':str(target),'manifest_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'covers':12,'unique_appearances':11,
    'all_size_duration_pass':True,'max_bytes':max(r['media_bytes'] for r in rows),'total_gif_bytes':sum(r['media_bytes'] for r in rows),'duration_ms_each':6000,
    'all_decoded_frames_source_exact':all(r['decoded_frames_source_pixels_match'] for r in checks['records']),
    'full_detail_crops_preserved':True,'original_mp4_preserved':all(Path(r['original_source']['path']).is_file() for r in rows),
    'archive':str(archive),'archive_bytes':archive.stat().st_size,'archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'protected_resource_keys':sorted(protected),
    'full_cycle_policy_pending':True,'shared_gallery_modified':False}
(OUT/'交付核验.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
