"""Submit existing three native captures as same-frame color comparisons; no new rendering or approval."""
import hashlib,io,json,shutil,zipfile
from datetime import datetime
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageSequence
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';D=A/'LW角色发黑_01a1f6a7';E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120')
C=R/'美术资产/审查接触表/20261120';P=C/'LW角色发黑_三款_01a1f6a7_1127'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();now=datetime.now().astimezone().isoformat()
assert C.is_dir() and not P.exists();review=read(D/'报审_三款对照.json');frozen=Path(review['source_frozen_sample_manifest']);assert sha(frozen)==review['source_frozen_sample_manifest_sha256'];assert review['ids']==['16166','16216','16054'] and review['leader_verdict']=='pending' and not review['ready_for_gallery']
stage={r['id']:r for r in read(E/'sample_stage.json')['records']};jobs=read(E/'jobs.json')['jobs'];assert all(jobs[s]['released'] for s in review['ids'])
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',22);small=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',17)
sheet=Image.new('RGB',(1536,1090),'#f2f3f5');draw=ImageDraw.Draw(sheet);draw.text((14,8),'LW角色受光修复｜左旧 / 右V28｜同机位、同帧号、同原生时刻｜颜色待leader确认',font=font,fill='#171a20');rows=[];P.mkdir()
for row,r in enumerate(review['records']):
 sid=r['id'];st=stage[sid];old_request=Path(st['old_capture_request']);assert sha(old_request)==st['old_capture_request_sha256'];old_cfg=read(old_request);new_cfg=read(Path(jobs[sid]['input'])/'requests'/(sid+'-cycle.json'))
 source_old=Path(r['old_native_png']['path']);source_new=Path(r['details_png']['path']);frameproof=[]
 with zipfile.ZipFile(source_old) as oz,zipfile.ZipFile(source_new) as nz:
  oldmeta=[json.loads(x) for x in oz.read('frames.jsonl').decode('utf-8-sig').splitlines() if x.strip()];newmeta=[json.loads(x) for x in nz.read('frames.jsonl').decode('utf-8-sig').splitlines() if x.strip()];op=json.loads(oz.read('probe.json'));np=json.loads(nz.read('probe.json'));od=json.loads(oz.read('done.json'));nd=json.loads(nz.read('done.json'))
  assert len(oldmeta)==len(newmeta)==r['native_frames'];assert od['fps']==nd['fps']==12 and abs(od['source_duration_seconds']-nd['source_duration_seconds'])<1e-7
  assert np['fixedComparisonCameraUsed'] and np['nativeVisibleLights']>=1 and 'LightData|OcclusionProbe' in np['perObjectLightFlags']
  poserr=max(abs(op['cameraPosition'][k]-np['cameraPosition'][k]) for k in ['x','y','z']);assert poserr<1e-5
  assert new_cfg['comparisonCameraEuler']==r['same_old_camera_euler'] and new_cfg['comparisonCameraFOV']==r['same_old_FOV']
  maxclock=0
  for old,new in zip(oldmeta,newmeta):
   assert old['index']==new['index'] and old['file']==new['file'] and abs(old['time_seconds']-new['time_seconds'])<1e-8 and abs(old['duration_seconds']-new['duration_seconds'])<1e-8
   maxclock=max(maxclock,abs(old['actual_engine_time']-new['actual_engine_time']));assert abs(new['actual_engine_time']-new['time_seconds'])<.015
  assert maxclock<.015
  oldnames={Path(n).name:n for n in oz.namelist() if n.endswith('.png')};newnames={Path(n).name:n for n in nz.namelist() if n.endswith('.png')};chosen=[0,len(newmeta)//2,len(newmeta)-1];y=62+row*342
  draw.text((14,y),sid+'  '+r['name']+'  |  '+str(len(newmeta))+'帧 / '+str(round(nd['source_duration_seconds'],4))+'s',font=font,fill='#171a20')
  for col,i in enumerate(chosen):
   ob=oz.read(oldnames[oldmeta[i]['file']]);nb=nz.read(newnames[newmeta[i]['file']]);oi=Image.open(io.BytesIO(ob)).convert('RGB');ni=Image.open(io.BytesIO(nb)).convert('RGB');assert oi.size==ni.size==(768,768)
   for offset,im in [(0,oi),(1,ni)]:sheet.paste(im.resize((256,256),Image.Resampling.LANCZOS),(col*512+offset*256,y+40))
   label='f'+str(i)+' / '+str(round(newmeta[i]['time_seconds'],4))+'s';draw.text((col*512+8,y+301),'旧 '+label,font=small,fill='#171a20');draw.text((col*512+264,y+301),'V28 '+label,font=small,fill='#171a20')
   frameproof.append({'index':i,'filename':oldmeta[i]['file'],'time_seconds':newmeta[i]['time_seconds'],'old_actual_engine_time':oldmeta[i]['actual_engine_time'],'new_actual_engine_time':newmeta[i]['actual_engine_time'],'old_source_png_sha256':hashlib.sha256(ob).hexdigest(),'new_source_png_sha256':hashlib.sha256(nb).hexdigest()})
 for key in ['comparison','old_cover','new_cover']:assert sha(Path(r[key]['path']))==r[key]['sha256']
 copy=P/(sid+'_旧新原帧三时点.png');shutil.copyfile(r['comparison']['path'],copy);assert sha(copy)==r['comparison']['sha256']
 with Image.open(r['new_cover']['path']) as gif:ms=sum(fr.info.get('duration',0) for fr in ImageSequence.Iterator(gif));assert ms==6000 and Path(r['new_cover']['path']).stat().st_size<=3*2**20
 rows.append({'id':sid,'name':r['name'],'same_camera_position_error_max':poserr,'camera_euler':new_cfg['comparisonCameraEuler'],'FOV':new_cfg['comparisonCameraFOV'],'all_frame_index_file_time_duration_pairs_match':True,'old_new_actual_engine_time_error_max':maxclock,'source_old_camera_request':str(old_request),'source_old_camera_request_sha256':sha(old_request),'native_frames':len(newmeta),'duration_seconds':nd['source_duration_seconds'],'selected_same_frames':frameproof,'uncropped_comparison':str(copy),'uncropped_comparison_sha256':sha(copy),'old_native_png':r['old_native_png'],'new_native_png':r['details_png'],'new_mp4':r['details_mp4'],'new_cover':r['new_cover'],'native_visible_lights':np['nativeVisibleLights'],'per_object_flags':np['perObjectLightFlags'],'source_bundles_match_old_native_SHA':r['source_bundles_match_old_native_SHA'],'source_shader_material_texture_changes':False,'max_edge_pixels':r['max_foreground_edge_pixels'],'error_magenta_pixels':r['exact_error_magenta_pixels'],'visual_color_verdict':'pending fresh review of contact; leader approval required','ready_for_gallery':False})
contact=C/'LW角色发黑_三款_同机位同帧_01a1f6a7.png';assert not contact.exists();sheet.save(contact)
leases=read(Path('C:/ADHD_agent/KB/方法论/活动程序开发/X3云Unity接入_20261117/awm_device_lease.json'));assert not any('01a1f6a7' in str(v.get('current_owner')) and v.get('state')=='in_use' for v in leases['devices'].values())
packet={'at':now,'authority':'latest received leader11:27; confirm color before batch','ids':review['ids'],'contact':str(contact),'contact_sha256':sha(contact),'records':rows,'source_frozen_sample_manifest':str(frozen),'source_frozen_sample_manifest_sha256':sha(frozen),'source_review_manifest':str(D/'报审_三款对照.json'),'source_review_manifest_sha256':sha(D/'报审_三款对照.json'),'source_scope':'Existing Android native same-camera captures, original frame indices/timing matched. Layout and equal downscale only; no exposure/tint/albedo edit. Full768x768 comparisons retained.','leader_verdict':'pending','ready_for_gallery':False,'bulk_started':False,'official_cover_replacements':0,'new_capture_jobs':0,'new_A_B_C':[0,0,0],'own_active_devices':0,'SS40_status':'挂起·待续','website_modified':False}
(P/'manifest.json').write_text(json.dumps(packet,ensure_ascii=False,indent=2),encoding='utf-8')
(P/'README.md').write_text('''# LW 三款颜色复核

请确认原角色颜色恢复、不过曝后再放批量。精确ID：16166 Abbaddon、16216 All Day Every Day、16054 Pug。16216按源名称标注，描述“火焰黑熊”身份未另获用户确认。

[总接触表](../LW角色发黑_三款_同机位同帧_01a1f6a7.png)：每对左旧右V28，三时点均为相同frame文件、相同原生时刻及原机位。各款原768×768三时点并排图在本目录；总表只等比例缩小。全量帧号/时间/持有时长已逐对核一致，实际引擎时刻差<0.015秒；原MP4与PNG路径见[manifest](manifest.json)。

修复仅通用LightData/OcclusionProbe旗标和Cull前中性白方向光，原生可见灯1；原Shader/材质/贴图/资源及周期不改，不在图上补色。三款已录且全部设备已归还，本次不再租机。leader_verdict=pending、ready=false、批量0、正式替换0；旧版保留，待颜色批后每10款按同ID封面替换报审，不重计新增外观。SS40已按11:27挂起，不继续追链。
''',encoding='utf-8')
print(json.dumps({'packet':str(P/'manifest.json'),'packet_sha256':sha(P/'manifest.json'),'contact':str(contact),'contact_sha256':sha(contact),'same_frame_pair_checks':sum(r['native_frames'] for r in rows),'camera_errors':[r['same_camera_position_error_max'] for r in rows],'clock_delta':[r['old_new_actual_engine_time_error_max'] for r in rows],'ready':False},ensure_ascii=False))
