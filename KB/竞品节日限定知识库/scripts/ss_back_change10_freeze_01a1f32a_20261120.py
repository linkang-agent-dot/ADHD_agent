"""Freeze4 new plus6 explicit cover updates, preserving all old full bytes and counts."""
import json,hashlib,subprocess,copy,shutil
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageSequence,ImageDraw,ImageFont
S=Path(__file__).resolve().parent;D=S.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
newpath=D/'报审_当前91新增4与近封面_1854/manifest.json';basepath=D/'报审_当前91第六批10款_1727/manifest.json';assert sha(newpath)=='dcf71979da4f4e6ee115ffd0c8618ed6e8dfc84d34a0be958a648eb5fa6707f5' and sha(basepath)=='4c423abe1055a42d84d374688081230732f053cbab517db5b604b9e413321ec6'
new=read(newpath);base=read(basepath);scope=read(D/'范围与进度.json');assert scope['qualified_count']==64 and scope['ready_count']==0
out=D/'报审_第七批10变更_4新增6封面_1904';assert not out.exists();records=copy.deepcopy(new['records']);proofs=[]
for r in records:r['change_kind']='new_configuration'
for jid,inp,ids in [('20261120-093147-0377dc','ss_back_encode_own_event4_tight6',['29201038','29201247','29201455','29201658']),('20261120-105842-91fb52','ss_back_encode_own_sixth_cover2_r11_pc39',['29201135','29201279'])]:
 source=E/'导出输入'/inp;folder=E/'导出作业'/jid/'out';candidate=read(folder/'manifest.json');assert not candidate['blocked'] and {r['id'] for r in candidate['records']}==set(ids)
 st=json.loads(subprocess.check_output([AWM,'status',jid,'--json'],encoding='utf-8'));vf=json.loads(subprocess.check_output([AWM,'verify',jid,'--dir',str(source),'--no-git','--json'],encoding='utf-8'));assert st['state']=='passed' and vf['matches'];proofs.append(dict(status=st,verify=vf))
 for sid in ids:
  prior=next(r for r in base['records'] if r['id']==sid);r=copy.deepcopy(prior);c=next(r for r in candidate['records'] if r['id']==sid);assert c['source_world_key']==r['source_world_key'] and c['max_foreground_edge_pixels']==c['max_exact_magenta_pixels']==0 and c['max_motion_pixels']>0 and c['native_engine_time_max_error_s']<.015
  for key in ['detail','mp4','original_frames']:
   media=r[key];assert Path(media['path']).is_file() and sha(Path(media['path']))==media['sha256']
  if sid in ['29201135','29201279']:
   cfg=read(source/'requests'/(sid+'-cycle.json'));full=cfg['full_details_source'];assert cfg['seconds']==6 and cfg['evidencePurpose']=='cover_only_6s_original_speed_not_full_cycle' and full['encoded_manifest_sha256']==sha(basepath) and full['prior_record_combined_media_sha256']==r['combined_media_sha256']
   for key in ['detail','mp4','original_frames']:assert full['detail_media'][key]['sha256']==r[key]['sha256']
   for key in ['rootBundle','rootPath','bundles','cameraEuler','expectedParticles','expectedAnimators','expectedSprites','expectedScripts']:assert cfg[key]==read(Path(prior['source_native_input'])/'requests'/(sid+'-cycle.json'))[key]
   note='封面另次6秒原速近景节选；详情沿用原完整区间宽景，主体偏小·待重取景'
   r['cover_capture_is_separate_take']=True;r['warnings']=['详情主体偏小·待重取景']
  else:
   assert c['capture_request_sha256']==prior['capture_request_sha256'] and c['original_native_probe_sha256']==prior['original_native_probe_sha256']
   for key in ['detail','mp4','original_frames']:assert c[key]['sha256']==r[key]['sha256']==c['full_details_reused_byte_identically'][key+'_sha256']
   note='封面原0–6秒全前景紧窗；完整详情原字节保留，主体偏小·待重取景'
  cover=copy.deepcopy(c['cover']);cover['path']=str(folder/cover['path']);assert sha(Path(cover['path']))==cover['sha256'];r.update(cover=cover,change_kind='cover_update_only',supersedes_manifest=str(basepath),supersedes_manifest_sha256=sha(basepath),prior_combined_media_sha256=prior['combined_media_sha256'],cover_update_source_record=c,cover_update_encode_job=jid,cover_update_input=str(source),full_details_source_unchanged=True,cover_note=note,display_note=prior.get('display_note','')+'；'+note,self_review_note='实际GIF四时点已看，主体、基座、原动态完整可辨；'+note,leader_verdict='pending',ready_for_gallery=False)
  r['combined_media_sha256']=hashlib.sha256(''.join(r[k]['sha256'] for k in ['cover','detail','mp4','original_frames']).encode()).hexdigest();records.append(r)
assert len(records)==len({r['id'] for r in records})==10
out.mkdir();sheet=Image.new('RGB',(1000,2200),'#eeeeee');draw=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',14)
for i,r in enumerate(records):
 assert r['cover']['bytes']<=3*2**20 and r['cover']['duration_ms']<=6000
 with Image.open(r['cover']['path']) as gif:
  assert sum(f.info.get('duration',0) for f in ImageSequence.Iterator(gif))==r['cover']['duration_ms']
  for col,n in enumerate([0,gif.n_frames//3,2*gif.n_frames//3,gif.n_frames-1]):
   gif.seek(n);im=gif.convert('RGB');im.thumbnail((235,190));sheet.paste(im,(col*250+(250-im.width)//2,i*220+25))
 draw.text((5,i*220+3),r['id']+' '+r['name']+' | '+('新增' if r['change_kind']=='new_configuration' else '仅封面更新'),font=font,fill='black')
 (out/'逐款JSON').mkdir(exist_ok=True);(out/'逐款JSON'/(r['id']+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
sheet.save(out/'十款实际GIF接触表.png');at=datetime.now().astimezone().isoformat();m=dict(at=at,game='SS',ids=[r['id'] for r in records],records=records,configuration_count=10,appearance_count=10,new_configuration_count=4,cover_update_count=6,new_A_B_C=[4,0,0],new_qualified_count=4,qualified_total=64,leader_pending_count=10,ready_for_gallery=False,contact_sheet=str(out/'十款实际GIF接触表.png'),contact_sheet_sha256=sha(out/'十款实际GIF接触表.png'),source_new_manifest=str(newpath),source_new_manifest_sha256=sha(newpath),source_prior_manifest=str(basepath),source_prior_manifest_sha256=sha(basepath),job_proofs=proofs,scope='Four new configurations already counted once by their frozen source manifest; six cover replacements add zero configurations. All full detail GIF/MP4/PNG bytes retained; both prior frozen manifests unchanged. Pending leader review, never overwrite approved media by ID alone.')
(out/'manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');(out/'README.md').write_text('# SS第七批：4新增＋6封面更新\n\n一张十款实际GIF接触表与逐款JSON。新增1595/1363/1368/1378，替封面1038/1247/1455/1658/1135/1279（完整ID见manifest）。新增只计4，累计64；ready=false，待leader。新封面均原速6秒且≤3MiB，全部原完整详情保留；另次近景与宽景详情明确区分。第六批及新增4源manifest均冻结不改。\n',encoding='utf-8')
scope.setdefault('cover_update_batches',[]).append(dict(manifest=str(out/'manifest.json'),sha256=sha(out/'manifest.json'),new_count_already_included=4,cover_update_count=6,ids=m['ids']));scope.update(at=at,next_work='64 self/ready0/rem27;seventh10 changes=4new+6cover updates frozen;0 own phone;U2D methods/activation audit pending.');(D/'范围与进度.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8')
contacts=S.parent/'美术资产/审查接触表/20261120/A主城_01a1f32a';contacts.mkdir(parents=True,exist_ok=True);shutil.copyfile(out/'十款实际GIF接触表.png',contacts/(out.name+'.png'));print(json.dumps(dict(manifest=str(out/'manifest.json'),sha256=sha(out/'manifest.json'),ids=m['ids'],new=4,updates=6,total=64,max_cover_MiB=max(r['cover']['bytes'] for r in records)/2**20),ensure_ascii=False))
