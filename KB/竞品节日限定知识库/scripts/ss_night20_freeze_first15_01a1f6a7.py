"""Freeze fifteen actually viewed candidates as10+5, no inherited gallery/host approval."""
import hashlib,io,json,zipfile
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageDraw,ImageSequence
R=Path(__file__).resolve().parent.parent;D=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f6a7';E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();records={}
for label in ['9','6']:
 m=read(D/('候选_回收'+label)/'manifest.json');assert not m['blocked']
 for r in m['records']:assert r['id'] not in records;records[r['id']]=r
assert len(records)==15
scope=read(D/'范围与进度.json');ordered=[sid for sid in scope['active_ids'] if sid in records];assert len(ordered)==15
small={'29200879','29201159','29200689','29200824'}
notes={'29200422':'雪人、城堡底座完整，原飘雪动态可见。','29200859':'章鱼船主体、浪花与触手特效完整，封面原速节选。','29200879':'金翼莲台主体可辨，原生及封面主体偏小，需重取景；未强开源inactive对象。','29201159':'红翼晶体主体可辨，原生及封面主体偏小，需重取景；未强开源inactive对象。','29200822':'象形雕像与山城完整，火光可见，未改源色。','29200821':'公牛山城完整，火光/飞鸟原动态，未改源色。','29200421':'雪人与蓝色冰晶城堡完整，原飘雪/晶体动态。','29200420':'粉色晶体脉冲高光完整，原亮闪保留，详情留原区间。','29200823':'紫色象形雕像为原预览颜色，底座与特效完整。','29200689':'浮空圣诞城堡完整、主体偏小，云雾与微粒原动态。','29200858':'章鱼船与浪花完整，原区间四十秒保留。','29200824':'金色飞龙雕像与山城完整、主体偏小；原发光高光节选。','29200875':'机甲身体与底座完整，9个原active Night保留，未发生原贴图请求。','29200209':'圣诞标牌/礼物/雪橇/城堡完整，源轨道移动原速保留。','29200210':'龙头与城堡完整，原机械、烟雾/微粒动态可见。'}
def thumb(sheet,im,x,y,w,h):
 im=im.copy();im.thumbnail((w,h),Image.Resampling.LANCZOS);sheet.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2))
batches=[]
for index,ids in enumerate([ordered[:10],ordered[10:]],1):
 dest=D/('报审_原prefab状态_首10' if index==1 else '报审_原prefab状态_续5');assert not dest.exists();dest.mkdir();(dest/'逐款JSON').mkdir();native=Image.new('RGB',(1250,225*len(ids)),'#f3f4f5');decoded=Image.new('RGB',(1200,270*len(ids)),'#f3f4f5');nd=ImageDraw.Draw(native);gd=ImageDraw.Draw(decoded);rows=[]
 for row,sid in enumerate(ids):
  r=json.loads(json.dumps(records[sid]));assert r['max_foreground_edge_pixels']==0 and r['max_exact_magenta_pixels']==0 and r['max_motion_pixels']>0 and r['native_night_asset_requests']==0 and r['cover']['duration_ms']<=6000 and r['cover']['bytes']<=3*2**20
  for field in ['cover','detail','mp4','original_frames']:assert sha(Path(r[field]['path']))==r[field]['sha256']
  r.update(qualified=True,self_visual_review='passed_with_small_subject_warning' if sid in small else 'passed',self_visual_review_note=notes[sid],self_review_scope='Native five temporal points and actual decoded GIF four points viewed; source counters/timing, every-frame edge and magenta, original motion and6s/3MiB gates passed. Restricted original-prefab preview, not complete world rendering.',warnings=(['主体偏小·待重取景'] if sid in small else []),leader_verdict='pending',ready_for_gallery=False,host_variant_leader_approved=False,qualification_scope='self_review_candidate_only')
  (dest/'逐款JSON'/(sid+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');rows.append(r);nd.text((8,row*225+3),sid+' | native0/25/50/75/end',fill='black')
  with zipfile.ZipFile(r['original_frames']['path']) as z:
   names=sorted(n for n in z.namelist() if n.startswith('frames/frame_') and n.endswith('.png'));assert len(names)==r['frames']
   for col,i in enumerate([0,len(names)//4,len(names)//2,len(names)*3//4,len(names)-1]):thumb(native,Image.open(io.BytesIO(z.read(names[i]))).convert('RGB'),250*col,row*225+20,250,200)
  timeline=[];pos=0
  with Image.open(r['cover']['path']) as gif:
   for fr in ImageSequence.Iterator(gif):timeline.append((pos,fr.convert('RGB').copy()));pos+=fr.info.get('duration',0)
  assert pos==r['cover']['duration_ms'];gd.text((8,row*270+3),sid+' | cover '+str(round(r['cover_start_native_frame']/r['source_fps'],3))+'s + '+str(pos/1000)+'s'+(' | SMALL SUBJECT' if sid in small else ''),fill='black')
  for col,t in enumerate([0,pos/3,pos*2/3,max(0,pos-10)]):thumb(decoded,max((x for x in timeline if x[0]<=t),key=lambda x:x[0])[1],300*col,row*270+20,300,240)
 native.save(dest/'原生区间接触表.png');decoded.save(dest/'封面GIF实际解码接触表.png')
 manifest={'at':datetime.now().astimezone().isoformat(),'ids':ids,'records':rows,'self_reviewed_candidate_count':len(ids),'qualified_count':len(ids),'qualified_count_scope':'self_review_only','ready_for_gallery':False,'leader_verdict':'pending','host_variant_leader_approved':False,'full_Night_runtime_restored':False,'native_world_daynight_equivalence_claimed':False,'source_contact':str(dest/'原生区间接触表.png'),'decoded_cover_contact':str(dest/'封面GIF实际解码接触表.png'),'source_contact_sha256':sha(dest/'原生区间接触表.png'),'decoded_cover_contact_sha256':sha(dest/'封面GIF实际解码接触表.png'),'source_scope':'Original prefab activation preserved; type0 high-detail Visibility source branch restored; unresolved AssetManager requests reject capture. No low-quality/world day-night/ILFix equivalence assertion. Original PNG recovered after Mac artifact failure via source-matched one-root jobs; independent cleanup evidence retained.'};(dest/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
 (dest/'README.md').write_text('# SS 原prefab状态原生候选\n\n精确ID：'+','.join(ids)+'。\n\n已逐款目视原生五时点及实际GIF解码四时点；封面≤6秒/3MiB，原区间MP4/GIF/PNG留详情，全部媒体SHA冻结。自验候选，leader与宿主待审，ready=false；不宣称世界昼夜/低配/热更环境等价，不增正式图库计数。主体偏小项目见manifest warnings，不冒称重取景已修。\n',encoding='utf-8');batches.append({'ids':ids,'manifest':str(dest/'manifest.json'),'sha256':sha(dest/'manifest.json'),'self_review_count':len(ids),'ready':False})
 for row in scope['records']:
  if row['id'] in ids:row.update(qualified=True,ready=False,state='self_reviewed_candidate_pending_leader',review_manifest=str(dest/'manifest.json'),review_manifest_sha256=sha(dest/'manifest.json'))
scope.update(at=datetime.now().astimezone().isoformat(),qualified_count=15,qualified_count_scope='self_review_only',ready=False,review_batches=batches,status='first15_self_reviewed_remaining5_in_progress');(D/'范围与进度.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8');(D/'首15报审回执.json').write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'batches':batches,'self_review_count':15,'gallery_ready_count':0},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'batches':batches,'self_review_count':15,'gallery_ready_count':0},ensure_ascii=False))
