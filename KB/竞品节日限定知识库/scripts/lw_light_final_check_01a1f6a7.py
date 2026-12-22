"""Final fresh delivery check: review bindings, media bytes, old-cover preservation and returned own devices."""
import hashlib,json
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';D=A/'LW角色发黑_01a1f6a7';E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
listing=read(A/'LW角色发黑_修复清单_20261120.json');review=read(D/'报审_三款对照.json');frozen=Path(review['source_frozen_sample_manifest']);assert sha(frozen)==review['source_frozen_sample_manifest_sha256'];assert len(listing['records'])==314 and len(set(listing['repair_candidate_ids']))==98
assert review['ids']==['16166','16216','16054'] and not review['ready_for_gallery'] and not review['qualified_replacement_count'] and not review['old_media_retired_or_changed']
for row in listing['records']:
    assert sha(Path(row['old_cover']['path']))==row['old_cover']['sha256']
    assert sha(Path(row['attached_shader_audit']))==row['attached_shader_audit_sha256']
for row in review['records']:
    for key in ['new_cover','details_mp4','details_png','comparison','old_cover','old_native_png']:
        obj=row[key];assert sha(Path(obj['path']))==obj['sha256'],(row['id'],key)
    assert row['new_cover']['duration_ms']==6000 and row['new_cover']['bytes']<=3*2**20
    assert row['native_visible_lights']>=1 and row['max_foreground_edge_pixels']==row['exact_error_magenta_pixels']==0
for obj in review['comparisons'].values():assert sha(Path(obj['path']))==obj['sha256']
assert sha(Path(review['decoded_GIF_contact']))==review['decoded_GIF_contact_sha256']
lease=read(Path(r'C:\ADHD_agent\KB\方法论\活动程序开发\X3云Unity接入_20261117\awm_device_lease.json'));active=[serial for serial,d in lease['devices'].items() if d.get('state')!='released' and '01a1f6a7' in str(d.get('current_owner'))];assert not active
result={'at':datetime.now().astimezone().isoformat(),'result':'passed_for_submission_not_leader_approval','listed_approved_IDs':314,'risk_candidates':98,'sample_ids':review['ids'],'all_old_cover_SHA_unchanged':True,'all_314_attached_shader_audit_SHA_bound':True,'all_sample_media_SHA_bound':True,'frozen_source_manifest_unchanged':True,'covers_all_6s_and_le3MiB':True,'all_sample_native_light_camera_time_edges_gates_passed':True,'active_own_device_leases':active,'new_A_B_C':[0,0,0],'replacements_committed':0,'leader_color_verdict':'pending','bulk_started':False,'website_modified':False}
(D/'交付自检.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
