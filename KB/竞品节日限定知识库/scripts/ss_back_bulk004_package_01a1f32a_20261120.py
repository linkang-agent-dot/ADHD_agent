"""Package six pending covers and four exact approved references, without changing old frozen media."""
import argparse,json,copy,hashlib,shutil
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageDraw,ImageFont
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['draft','freeze']);a=ap.parse_args()
D=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120');O=D/'bulk004接回_2003'
B=Path('C:/ADHD_agent/KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a')
rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
out=O/'六待审四已批_交付';draft=out/'candidate_manifest.json';stage=B/'报审_bulk004十责任_6待审4已批_2045'
if a.mode=='draft':
 assert not out.exists();out.mkdir();source=rd(O/'当前媒体只读索引.json');records={r['id']:copy.deepcopy(r) for r in source['records']}
 tight=rd(O/'五款紧窗候选_2012/manifest.json');records.update({r['id']:copy.deepcopy(r) for r in tight['records'] if r['id']!='29201052'})
 old=next(r for r in tight['records'] if r['id']=='29201052');r=copy.deepcopy(old)
 nearfolder=D/'导出作业/20261120-123017-9f21a7/out';near=rd(nearfolder/'manifest.json')['records'][0]
 assert near['id']=='29201052' and near['max_foreground_edge_pixels']==near['max_exact_magenta_pixels']==0
 r['superseded_low_resolution_tight_cover']=r['cover'];r['cover']=copy.deepcopy(near['cover']);r['cover']['path']=str(nearfolder/r['cover']['path'])
 r['cover_source_native_job']='20261120-122730-8340d0';r['cover_source_encode_job']='20261120-123017-9f21a7'
 r['cover_separate_native_frames']=copy.deepcopy(near['original_frames']);r['cover_separate_native_frames']['path']=str(nearfolder/near['original_frames']['path'])
 r['separate_near_camera_evidence']=near['separate_near_camera_evidence'];r['full_interval_details_source']=near['full_interval_details_source']
 for k in ['detail','mp4','original_frames']:assert r[k]['sha256']==near['full_interval_details_source']['detail_media'][k]['sha256']
 assert r['frames']==223 and abs(r['native_interval_seconds']-18.53333282470703)<1e-5
 r['cover_note']='另次高清原生6秒原速节选，完整18.53秒原生区间见详情；自然预滚103帧，不跳片、不倍速'
 r['cover_label']='原速节选，完整周期见详情'
 r['cover_postprocess_evidence']={'new_capture':True,'native_resolution':[1024,1024],'prior_low_resolution_crop_not_qualified':True,'full_details_unchanged':True,'original_Animator_Play_or_seek_invoked':False}
 r['capture_scope_note']='新封面使用既有R5载体默认零昼夜全局；父输入为校准用途，其批准不继承。本次新拍仅主城预览，并非原客户端地图实拍；完整旧区间留详情。'
 r['encoder_dependency_note']='本次冻结输入wheels为空（跨盘准备中断），实际编码在pc-2010092既有Python环境通过；不伪称锁定随包依赖，不修改原冻结输入。'
 r['warnings']=list(dict.fromkeys(r.get('warnings',[])+['详情仍为原宽景；不宣称全周期主体尺度修好']))
 records['29201052']=r
 audits={r['id']:r for r in rd(O/'六根原prefab动态审计.json')['records']};pending=list(audits);closed=source['approved_reference_ids']
 assert set(pending).isdisjoint(closed) and len(pending)==6 and len(closed)==4
 checks=[]
 for sid in source['ids']:
  r=records[sid]
  for key in ['cover','detail','mp4','original_frames']:
   info=r[key];p=Path(info['path']);exists=p.is_file()
   if sid in pending or key!='original_frames':assert exists,(sid,key,str(p))
   if exists:assert sha(p)==info['sha256'] and p.stat().st_size==info['bytes'],(sid,key,'SHA/size')
   checks.append(dict(id=sid,media=key,path=str(p),exists=exists,sha_verified=exists,old_approved_raw_retired=not exists and sid in closed and key=='original_frames'))
  assert r['cover']['bytes']<=3*2**20 and r['cover']['duration_ms']<=6000 and r['cover']['speed']==1
  with Image.open(r['cover']['path']) as gif:assert sum(gif.seek(n) or gif.info['duration'] for n in range(gif.n_frames))==r['cover']['duration_ms']
  if sid in pending:
   audit=audits[sid];r.update(has_dynamic=True,dynamic_verdict='有动态',dynamic_evidence=audit['dynamic_evidence'],source_path=audit['source_path'],source_sha256=audit['source_sha256'],dynamic_audit=str(O/'六根原prefab动态审计.json'),qualified=False,self_visual_review='pending_actual_final_contact',ready_for_gallery=False,leader_verdict='pending_exact_new_cover_review',business_owner='01a1f32a')
   r['prior_delegation_history']={k:r.pop(k) for k in ['delegated_to','delegated_at','delegation_authority','counted_in_01a1f316_scope'] if k in r}
   r['qualification_gaps']=r.get('warnings',[])
   r['combined_media_sha256']=hashlib.sha256(''.join(r[k]['sha256'] for k in ['cover','detail','mp4','original_frames']).encode()).hexdigest()
  else:r['delivery_role']='既有正式已批原版引用，不重录、不重计、不覆盖'
 result=dict(at=datetime.now().astimezone().isoformat(),configuration_count=10,appearance_count=10,ids=source['ids'],pending_review_ids=pending,approved_reference_ids=closed,qualified_count=0,new_qualification_count=0,ready_for_gallery=False,leader_pending_count=6,approved_references_count=4,new_A_B_C=[0,0,0],transferred_existing_pending_count=3,formerly_rejected_rescued_ids=['29201189','29201190','29201052'],source_manifest=str(O/'当前媒体只读索引.json'),source_manifest_sha256=sha(O/'当前媒体只读索引.json'),approved_reference_manifest=rd(B/'bulk004_最新09时06接回_2003.json')['closed_manifest'],approved_reference_manifest_sha256=rd(B/'bulk004_最新09时06接回_2003.json')['closed_manifest_sha256'],checks=checks,records=[records[sid] for sid in source['ids']],scope='十责任ID归档：6待审+4已批引用；仅3原退回款救回为本轮新增合格，另3为既有待审迁入，4正式已批不重计。')
 write(draft,result)
 sheet=Image.new('RGB',(1000,2350),'#eeeeee');draw=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
 for i,r in enumerate(result['records']):
  status='已批原版引用·不重计' if r['id'] in closed else '本轮待审封面'
  draw.text((5,i*235+2),r['id']+' '+r['name']+' '+status,font=font,fill='black')
  with Image.open(r['cover']['path']) as gif:
   for col,n in enumerate([0,gif.n_frames//3,2*gif.n_frames//3,gif.n_frames-1]):
    gif.seek(n);im=gif.convert('RGB');im.thumbnail((235,205));sheet.paste(im,(col*250+(250-im.width)//2,i*235+27))
 sheet.save(out/'十责任ID_实际GIF接触表.png');print(json.dumps(dict(candidate=str(draft),contact=str(out/'十责任ID_实际GIF接触表.png')),ensure_ascii=False))
else:
 note=rd(out/'visual_review.json');d=rd(draft);assert note['actual_final_GIF_contact_viewed'] is True and set(note['accepted_ids'])==set(d['pending_review_ids'])
 assert not stage.exists();scopepath=B/'范围与进度.json';before=scopepath.read_bytes();scope=rd(scopepath);assert scope['qualified_count']==64 and scope['effective_scope_count']==97
 for r in d['records']:
  if r['id'] not in d['pending_review_ids']:continue
  assert not next(x for x in scope['records'] if x['id']==r['id'])['qualified']
  r.update(qualified=True,self_visual_review='passed',self_review_at=note['at'],self_review_note=note['per_id_notes'][r['id']],ready_for_gallery=False,leader_verdict='pending_exact_new_cover_review')
 d.update(qualified_count=6,new_qualification_count=3,new_A_B_C=[3,0,0],self_reviewed_transferred_existing_count=3,visual_review=str(out/'visual_review.json'),visual_review_sha256=sha(out/'visual_review.json'))
 stage.mkdir();write(stage/'manifest.json',d);shutil.copyfile(out/'十责任ID_实际GIF接触表.png',stage/'接触表_十责任ID.png')
 for r in d['records']:write(stage/(r['id']+'.json'),r)
 digest=sha(stage/'manifest.json')
 for r in d['records']:
  if r['id'] not in d['pending_review_ids']:continue
  own=next(x for x in scope['records'] if x['id']==r['id']);own.update(qualified=True,ready_for_gallery=False,state='self_visual_passed_leader_pending',media_record=r,manifest=str(stage/'manifest.json'),manifest_sha256=digest,has_dynamic=True,dynamic_evidence=r['dynamic_evidence'],dynamic_audit=r['dynamic_audit'],original_source_path=r['source_path'],original_source_sha256=r['source_sha256'])
 scope.update(at=datetime.now().astimezone().isoformat(),qualified_count=70,ready_count=0,next_work='bulk004六款本轮自验待批（3救回新增+3既有待审迁入）；另4正式已批原版不重计。当前97未批责任内70自验待批、27待续；不进bulk001–003对方在途。')
 scope['review_batches'].append(dict(manifest=str(stage/'manifest.json'),sha256=digest,ids=d['pending_review_ids'],new_global_A=3,transferred_existing_pending=3,approved_references=d['approved_reference_ids']))
 assert sum(bool(r['qualified']) for r in scope['records'])==70 and scopepath.read_bytes()==before
 write(scopepath,scope)
 (stage/'README.md').write_text('# SS bulk004：6款待审，4款既有已批引用\n\n精确十ID及每款媒体以 manifest.json 为准。4已批原版不覆盖、不新增；6待审的 ready_for_gallery=false，等待本次精确新封面批准。\n\n1189/1190/1472/1475由原PNG全前景紧窗裁空白，未擦粒子；1178复用已出的近景封面；1052另次1024原生近景6秒自然预滚，不跳片。完整原GIF/MP4/PNG保留原SHA。1052父R5校准用途不继承批准；实际worker使用已有Python依赖。\n\n本轮新增合格A动态3（1189/1190/1052原退回救回），已有待审迁入3（1472/1475/1178），已批引用4；不得报10新增。当前主城有效责任97：70自验待批、27待续。\n',encoding='utf-8')
 print(json.dumps(dict(manifest=str(stage/'manifest.json'),sha256=digest,self_reviewed_pending=6,new_global_A=3,transferred_existing=3,approved_references=4,scope_self_reviewed=70,remaining=27),ensure_ascii=False))
