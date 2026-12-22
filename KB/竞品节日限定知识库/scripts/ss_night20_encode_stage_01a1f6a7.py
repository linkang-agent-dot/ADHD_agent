"""Own immutable Windows Python3.9 export input; inherited original-pixel codec and exact scope."""
import argparse,hashlib,json,shutil,subprocess,sys
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--batch',choices=['001','002'],required=True);a=ap.parse_args()
R=Path(__file__).resolve().parent;E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120');U=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source=E/'原生输入'/('ss_visibility_'+a.batch);dest=E/'导出输入'/('ss_night20_encode_'+a.batch);assert not dest.exists();assert (U/'编码依赖_cp39').is_dir();entry=read(E/'jobs.json')['jobs'][a.batch];job=entry['job'];AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe')
def command(argv,**kw):return subprocess.run(argv,capture_output=True,encoding='utf-8',errors='replace',check=True,**kw)
status=json.loads(command([AWM,'status',job,'--json']).stdout);assert status['state'] in ['running','passed'];verify=json.loads(command([AWM,'verify',job,'--json'],cwd=source).stdout);assert verify['matches']
dest.mkdir(parents=True);(dest/'tools').mkdir()
for src,name in [(R/'ss_city_encode_worker_01a1f316_20261120.py','encode.py'),(R/'original_gif_codec.py','original_gif_codec.py'),(source/'batch.json','batch.json')]:shutil.copyfile(src,dest/name)
shutil.copytree(source/'requests',dest/'requests');shutil.copytree(U/'编码依赖_cp39',dest/'wheels');ffmpeg=shutil.which('ffmpeg');assert ffmpeg;shutil.copyfile(ffmpeg,dest/'tools/ffmpeg.exe')
scope=read(R.parent/'美术资产/主城皮肤_批次_20261119/SS/batch.json');ids=[r['id'] for r in read(source/'batch.json')['runs']];metadata={r['id']:r for r in scope['records'] if r['id'] in ids};assert len(ids)==len(metadata)==10
(dest/'metadata.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding='utf-8')
(dest/'source_job.json').write_text(json.dumps({'job':job,'verify':verify,'source_input_sha256':sha(source/'input.json'),'source_APK_sha256':read(source/'input.json')['sha256']},ensure_ascii=False,indent=2),encoding='utf-8')
p=dest/'encode.py';code=p.read_text(encoding='utf-8');anchor="  (dest/'record.json').write_text";assert code.count(anchor)==1
extra="""  record.update(display_note='原资源原生播放·保留原prefab启用状态与原Sprite平面45/45正交预览；原Visibility高细节分支；世界昼夜/低配/热更等价未验证；不宣称全部随机粒子严格回相',source_root=run['source_root'],source_root_sha256=run['source_root_sha256'],previewScope=cfg['previewScope'],native_night_scope=probe['nightScope'],native_night_count=probe['nightCount'],native_night_active=probe['nightActive'],native_night_runtime_load=probe['nightRuntimeLoad'],native_night_enable_calls=probe['nightEnableCalls'],native_night_refresh_calls=probe['nightRefreshCalls'],native_night_unload_calls=probe['nightUnloadCalls'],native_night_asset_requests=probe['nightAssetRequestCalls'],full_Night_runtime_restored=False,source_required_interval_s=run['source_required_interval_s'],period_scope='Existing SS finite/clip interval and loop-LCM bounded60s; no strict all-emitter loop assertion',preview_camera_fit_mode='original_full_interval_native_foreground_union',native_pixel_fit_frames=probe['pixelFitFrames'])
  assert probe['nightAssetRequestCalls']==0 and probe['nightRuntimeLoad'] and probe['nightCount']==len(cfg['expectedScripts']) and cfg['previewScope']=='original_prefab_state_no_world_override'
"""
code=code.replace(anchor,extra+anchor);p.write_text(code,encoding='utf-8');compile(code,str(p),'exec')
identity={'source_job':job,'ids':ids,'source_input_sha256':sha(source/'input.json'),'source_verify':verify,'encoder_sha256':sha(p),'codec_sha256':sha(dest/'original_gif_codec.py'),'python_target':'3.9 Windows AMD64','ready':False};(dest/'input.json').write_text(json.dumps(identity,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'input':str(dest),'source_job':job,'ids':ids},ensure_ascii=False))
