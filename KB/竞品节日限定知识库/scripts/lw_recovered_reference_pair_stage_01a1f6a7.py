"""Stage16020/16022 from exact old requests + recovered original PNGs. D-only and deduplicated native inputs."""
import argparse,json,hashlib,shutil,os,zipfile,struct,zlib
from pathlib import Path
from datetime import datetime
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['stage','attach']);a=ap.parse_args()
D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120');E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120');target=D/os.environ.get('LW_LIGHT_STAGE_BATCH_NAME','冲刺准备_回收原帧2_r2');ids=os.environ.get('LW_LIGHT_STAGE_IDS','16020,16022').split(',');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if a.mode=='attach':
 assert read(target/'sample_stage.json')['ids']==ids
 assert all((target/'native_inputs'/sid/'requests'/(sid+'-cycle.json')).is_file() and not (target/'native_inputs'/sid/'LwCityOriginal.apk').exists() for sid in ids)
 apk=D/'UnityProjectOriginalPreroll/outputs_r2/LwCityOriginal.apk';assert sha(apk)=='371f515e5c34c69786626c7501cd92e9e662584137c9483e16ae1790ffa9df51'
 for sid in ids:
  inp=target/'native_inputs'/sid;assert not (inp/'LwCityOriginal.apk').exists();os.link(apk,inp/'LwCityOriginal.apk');(inp/'input.json').write_text(json.dumps({'package':'com.tap4fun.lwlight01a1f6a7','revision':'V28-full-original-preroll','sha256':sha(apk)},indent=2),encoding='utf-8')
 (target/'jobs.json').write_text('{"jobs":{}}',encoding='utf-8');print(json.dumps({'attached':ids}));raise SystemExit()
assert not target.exists() and shutil.disk_usage('D:/').free>5.1*2**30;target.mkdir();records=[]
scope={r['id']:r for r in read(E/'approved_scope.json')['records']};recovered={r['id']:r for r in read(D/'余19原workspace续查/原PNG回收14/回收验证.json')['records']}
more=D/'余5原裁框像素消歧/原PNG回收4/回收验证.json'
if more.is_file():recovered.update({r['id']:r for r in read(more)['records']})
one=D/'16027已批旧来源绑定/原PNG回收1/回收验证.json'
if one.is_file():recovered.update({r['id']:r for r in read(one)['records']})
overrides_path=os.environ.get('LW_LIGHT_ORIGINAL_REQUEST_MAP')
overrides=read(Path(overrides_path)) if overrides_path else {}
canonical=D/'原生束缓存';canonical.mkdir(exist_ok=True);existing=D/'冲刺准备_原PNG恢复16024_R3/native_inputs/16024/original-bundles';seed={sha(p):p for p in existing.iterdir() if p.is_file()}
template=D/'冲刺准备_原PNG恢复16024_R3/native_inputs/16024'
B=Path('D:/gamelab_cache/last_war/city_dlc_20261119');catalog={r['name']:r for r in read(B/'city_root_dlc_map.json')['bundle_index'].values()}
def normalized_original(b):
 c=catalog[b['name']]
 for parent in [B/'original_cdn',B/'half_01a1f316/original_cdn',B/'half_01a1f316/original_cdn_retry1',B/'half_01a1f316/original_cdn_retry2']:
  src=parent/b['name']
  if not src.is_file() or src.stat().st_size!=c['size']:continue
  raw=src.read_bytes()
  if zlib.crc32(raw)!=c['crc']:continue
  assert raw.startswith(b'UnityFS\0') and struct.unpack_from('>I',raw,8)[0]==7;pos=12;strings=[]
  for _ in range(2):end=raw.index(0,pos);strings.append(raw[pos:end]);pos=end+1
  size,compressed,uncompressed,flags=struct.unpack_from('>QIII',raw,pos);assert size==len(raw);old_start=(pos+20+15)//16*16
  head=b'UnityFS\0'+struct.pack('>I',7)+strings[0]+b'\0'+b'2019.4.41f1\0';new_start=(len(head)+20+15)//16*16
  data=head+struct.pack('>QIII',len(raw)+new_start-old_start,compressed,uncompressed,flags);data+=b'\0'*(new_start-len(data));data+=raw[old_start:]
  assert hashlib.sha256(data).hexdigest()==b['sha256'];return data
 raise AssertionError(('No original CRC/SHA matched source',b['name']))
for sid in ids:
 row=scope[sid];old=row['approved_record'];request=(Path(old['original_evidence_directory']) if old.get('original_evidence_directory') else Path(row['manifest']).parent/'原证据'/sid)/'capture_request.json'
 if sid in overrides:
  override=overrides[sid];request=Path(override['path']);assert sha(request)==override['sha256']
 cfg=read(request);manual=cfg.get('manualOriginalState') is True and cfg.get('expectedDirectors')==0
 assert cfg['skinId']==sid and cfg['capture'] is True and (manual or cfg.get('expectedDirectors')==1 or (cfg.get('expectedDirectors',0)>1 and cfg.get('sourcePrimaryDirectorAssetName')))
 allowed={'SimpleAnimation','LookAtY','SceneLODEffect','ObjectScalePasser','ShadowLODComponent','ParticleRenderAdjuster','TrailRenderAdjuster','NovaDistortionCounter'}
 if manual:
  proof=cfg['manualOriginalStateProof'];assert cfg['restoreSimpleAnimations'] and cfg['originalStateName']==proof['selected_state'] and proof['display_label']=='原片段手动触发展示·非地图默认自动循环'
  assert sha(Path(proof['source_fields']))==proof['source_fields_sha256'] and sha(Path(proof['authority']))==proof['authority_sha256']
  if cfg.get('expectedWorldEffects',0)>0:allowed.add('WorldBuildingAniEffect')
 assert set(cfg['originalScripts'])<=allowed
 if 'NovaDistortionCounter' in cfg['originalScripts']:
  assert cfg.get('restoreNovaDistortion') is True and cfg.get('expectedNovaCounters',0)>0
  for b in cfg['bundles']:
   if b['name']=='lw_original_nova_apply_host_container':assert (canonical/b['sha256']).is_file() and sha(canonical/b['sha256'])==b['sha256'],'Require exact recovered original Nova container, never rebuild shaders'
 archive=Path(recovered[sid]['local_archive']);assert sha(archive)==recovered[sid]['archive_SHA256']
 with zipfile.ZipFile(archive) as z:probe=json.loads(z.read('probe.json'));frame_count=len(z.read('frames.jsonl').decode('utf-8-sig').splitlines())
 inp=target/'native_inputs'/sid;(inp/'requests').mkdir(parents=True);(inp/'original-bundles').mkdir();sources=[]
 for b in cfg['bundles']:
  digest=b['sha256'];p=canonical/digest
  if not p.exists():
   if digest in seed:os.link(seed[digest],p)
   else:
    source=E/'immutable_bundles'/digest
    if source.is_file():
     assert sha(source)==digest and shutil.disk_usage('D:/').free-source.stat().st_size>5.05*2**30;shutil.copyfile(source,p)
    else:
     data=normalized_original(b);assert shutil.disk_usage('D:/').free-len(data)>5.05*2**30;p.write_bytes(data)
  assert sha(p)==digest;os.link(p,inp/'original-bundles'/b['file']);sources.append({'native_sha256':digest,'old_native_bytes_matched':True,'source':str(p)})
 cam=old['camera'];cfg.update(timelineMode=not manual,fixedComparisonCamera=True,comparisonCameraPosition=cam['position'],comparisonCameraEuler=dict(zip(['x','y','z'],cam['euler'])),comparisonCameraFOV=cam.get('field_of_view',cam.get('FOV',10)))
 assert isinstance(probe['preflightFrames'],int) and probe['preflightFrames']>=0;cfg['comparisonPreflightFrames']=probe['preflightFrames']
 if manual:assert probe['preflightFrames']==0,'Particle player has no preflight adapter; do not pretend timeline adapter applies'
 for capture,phase in [(False,'diagnostic'),(True,'cycle')]:
  (inp/'requests'/(sid+'-'+phase+'.json')).write_text(json.dumps(dict(cfg,capture=capture,runId=sid+'-'+phase),ensure_ascii=False,indent=2),encoding='utf-8')
 for name in ['device_batch.py','png_probe.py']:shutil.copyfile(template/name,inp/name)
 (inp/'batch.json').write_text(json.dumps({'runs':[{'id':sid,'name':old['name']}],'configuration_count':1,'appearance_count':1,'mode':'timeline','comparison_only':True,'new_A_B_C':[0,0,0]},ensure_ascii=False,indent=2),encoding='utf-8')
 original=dict(old['original_frames']);old['original_frames']={'path':str(archive),'sha256':recovered[sid]['archive_SHA256'],'bytes':archive.stat().st_size,'legacy_archive_missing':original,'recovered_from_original_job':recovered[sid]['source_job'],'new_container_not_original_deleted_ZIP':True,'provenance':str(D/'余19原workspace续查/原PNG回收14/回收验证.json')}
 records.append({'id':sid,'name':row['name'],'old_approved_manifest':row['manifest'],'old_capture_request':str(request),'old_capture_request_sha256':sha(request),'old_record':old,'fixed_camera':cam,'input':str(inp),'native_bundles':sources,'source_shaders_materials_textures_changed':False,'new_A_B_C':[0,0,0],'original_preflight_frames':probe['preflightFrames'],'expected_original_frames':frame_count})
assert shutil.disk_usage('D:/').free>5*2**30
(target/'sample_stage.json').write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'ids':ids,'records':records,'website_modified':False},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'staged':ids,'D_free_GiB':round(shutil.disk_usage('D:/').free/2**30,3),'original_preflight':[r['original_preflight_frames'] for r in records]}))
