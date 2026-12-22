"""Freeze each10 after explicit native/GIF visual annotations; no approval inheritance."""
import argparse,hashlib,json,shutil
from datetime import datetime
from pathlib import Path
from PIL import Image
ap=argparse.ArgumentParser();ap.add_argument('--half',choices=['first','second'],required=True);a=ap.parse_args();R=Path(__file__).resolve().parent.parent;D=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f6a7';E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();now=datetime.now().astimezone().isoformat()
review=read(D/'余20_逐款视觉复核.json');groups=['031','032'] if a.half=='first' else ['033','034'];sources=[read(D/('余20候选_'+g)/'manifest.json') for g in groups];rows=[]
for m in sources:
 assert len(m['records'])==5 and not m['blocked']
 for src in m['records']:
  r=json.loads(json.dumps(src));v=review['records'][r['id']];assert v['native_contact_seen'] and v['actual_decoded_GIF_seen'] and v['visual_passed'];assert r['native_night_correct_type_calls']==r['native_night_asset_requests']==r['max_foreground_edge_pixels']==r['max_exact_magenta_pixels']==0 and r['native_screen_sleep_timeout']==-1 and r['max_motion_pixels']>0 and r['native_engine_time_max_error_s']<.015
  assert r['cover']['duration_ms']==6000 and r['cover']['bytes']<=3*2**20
  for kind in ['cover','detail','mp4','original_frames']:assert Path(r[kind]['path']).is_file() and Path(r[kind]['path']).stat().st_size==r[kind]['bytes']
  r.update(qualified=True,qualification_scope='self_review_only',self_visual_review='passed_with_small_subject_warning' if v.get('warnings') else 'passed',self_visual_review_note=v['note'],warnings=v.get('warnings',[]),leader_verdict='pending',ready_for_gallery=False,host_variant_leader_approved=False);rows.append(r)
ids=[r['id'] for r in rows];remaining=read(D/'恢复余20_1347.json')['remaining_ids'];assert ids==(remaining[:10] if a.half=='first' else remaining[10:]) and not (set(ids)&set(read(D/'leader已批20_1347/manifest.json')['ids']))
dest=D/('报审_余20_首10' if a.half=='first' else '报审_余20_第二10');assert not dest.exists();dest.mkdir();(dest/'逐款JSON').mkdir()
for r in rows:(dest/'逐款JSON'/(r['id']+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
for field,name in [('source_contact','原生区间接触表.png'),('decoded_cover_contact','封面GIF实际解码接触表.png')]:
 images=[Image.open(m[field]) for m in sources];assert images[0].width==images[1].width;canvas=Image.new('RGB',(images[0].width,sum(im.height for im in images)))
 y=0
 for im in images:canvas.paste(im,(0,y));y+=im.height
 canvas.save(dest/name)
m={'at':now,'ids':ids,'records':rows,'self_reviewed_candidate_count':10,'qualified_count':10,'qualified_count_scope':'self_review_only','leader_verdict':'pending','ready_for_gallery':False,'source_contact':str(dest/'原生区间接触表.png'),'decoded_cover_contact':str(dest/'封面GIF实际解码接触表.png'),'source_contact_sha256':sha(dest/'原生区间接触表.png'),'decoded_cover_contact_sha256':sha(dest/'封面GIF实际解码接触表.png'),'visual_annotations':str(D/'余20_逐款视觉复核.json'),'visual_annotations_sha256_at_freeze':sha(D/'余20_逐款视觉复核.json'),'source_candidates':[{'manifest':str(D/('余20候选_'+g)/'manifest.json'),'sha256':sha(D/('余20候选_'+g)/'manifest.json')} for g in groups],'source_scope':'Original prefab activation and serialized enum retained; original null-reference Visibility/Sorting semantics. No startup CorrectElementType/auto play. No world day/night, low-quality, dynamic loader or ILFix equivalence claimed.','full_world_Night_equivalence':False,'new_approval_inherited':False,'small_subject_warning_ids':[r['id'] for r in rows if r.get('warnings')],'new_appearance_counted_from_review':False}
(dest/'manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');(dest/'README.md').write_text('# SS 剩余批次十款候选\n\n精确ID：'+','.join(ids)+'。原速高光6秒≤3MiB，完整区间MP4/GIF/原PNG留E盘；原生五时点及实际GIF四时点已目视。原枚举、源启用状态、PS/Shader/材质不改，原纠正调用0，保原排序组件。自验通过待leader，ready=false，不继承前20的批准；小主体警示见manifest。\n',encoding='utf-8')
ledger=read(D/'范围与进度.json');batch={'ids':ids,'manifest':str(dest/'manifest.json'),'sha256':sha(dest/'manifest.json'),'count':10,'leader_verdict':'pending','ready':False};newbatches=ledger.get('remaining20_review_batches',[]);assert not any(set(x['ids'])&set(ids) for x in newbatches);newbatches.append(batch);ledger.update(remaining20_review_batches=newbatches,remaining20_self_review_count=sum(x['count'] for x in newbatches),remaining20_unreviewed_ids=[sid for sid in remaining if sid not in {i for b in newbatches for i in b['ids']}],approved_count=20,current_task_status='remaining20 partial self review, pending leader' if len(newbatches)==1 else 'remaining20 all self reviewed delivered pending leader');(D/'范围与进度.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(batch,ensure_ascii=False))
