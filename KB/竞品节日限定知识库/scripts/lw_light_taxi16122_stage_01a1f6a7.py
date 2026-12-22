"""Prepare source-identical Taxi Lord V28 comparison without reopening original154."""
import json,hashlib,os,shutil,sys,subprocess
from pathlib import Path
from datetime import datetime
sys.stdout.reconfigure(encoding='utf-8')
S=Path(__file__).resolve().parent;A=S.parent/'美术资产/交付暂存/A主城_20261119';D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120');T=D/'LW新增待核16122_2348';assert not T.exists()
rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
handoff=A/'LW角色发黑_补达1027_01a1f32a/核对回执.json';assert sha(handoff)=='6fc6010bce7278bc1d375c5c325f4ed140b18a19b517394efacb78f05476c188'
row=next(r for r in rd(handoff)['records'] if r['id']=='16122');oldrecord=A/'LastWar原Timeline_第九批M_0342/逐款JSON/16122.json';old=rd(oldrecord)
source=Path('E:/CompetitorRender/LWFront_01a1f32a_20261119/原AWM输入/lwcity_v14-timeline-M4-0325');old_request=A/'LastWar原Timeline_第九批M_0342/原证据/16122/capture_request.json';cfg=rd(old_request)
assert cfg==rd(source/'requests/16122-cycle.json') and cfg['skinId']=='16122'
oldnative=Path('E:/CompetitorRender/LWFront_01a1f32a_20261119/原AWM作业/20261119-192557-e77746/out/16122/cycle');probe=rd(oldnative/'probe.json');done=rd(oldnative/'done.json');times=[json.loads(x) for x in (oldnative/'frames.jsonl').read_text(encoding='utf-8').splitlines()]
assert probe['phase']=='done' and probe['preflightFrames']==0 and probe['cameraPosition']==old['camera']['position'];assert probe['framesWritten']==len(times)==220 and abs(probe['timelineDuration']-18.333333333332)<1e-6
host=D/'UnityProjectOriginalPreroll';outputs=host/'outputs_r2';prep=rd(outputs/'source_preparation.json');pipeline=host/'Assets/OriginalPreview/LwNativePipelineAsset.cs'
assert rd(outputs/'build-result.json')=={'result':'Succeeded','errors':0} and rd(outputs/'android-process-result.json')['exitCode']==0
assert sha(pipeline)==prep['pipeline_sha256']=='44e3570dbdbc86c41c0c49fda1d333be219e275d606bc40bfd79b36d7a77eaad'
assert rd(outputs/'ndk-preferences-before.json')==rd(outputs/'ndk-preferences-after.json')
for r in prep['original_component_files_unchanged']:assert sha(host/r['relative'])==r['sha256']
apk=outputs/'LwCityOriginal.apk';assert sha(apk)=='371f515e5c34c69786626c7501cd92e9e662584137c9483e16ae1790ffa9df51'
assert sha(Path(old['original_source']['path']))==old['original_source']['sha256']
bytes_needed=sum((source/'original-bundles'/b['file']).stat().st_size for b in cfg['bundles']);assert shutil.disk_usage('D:/').free>=5*2**30+bytes_needed+80*2**20
I=T/'native_input';(I/'requests').mkdir(parents=True);(I/'original-bundles').mkdir();(T/'旧参照').mkdir()
bundles=[]
for b in cfg['bundles']:
 p=source/'original-bundles'/b['file'];assert sha(p)==b['sha256'];q=I/'original-bundles'/b['file'];shutil.copyfile(p,q);assert sha(q)==b['sha256'];bundles.append(dict(file=b['file'],source=str(p),sha256=b['sha256']))
camera=old['camera'];cfg.update(fixedComparisonCamera=True,comparisonCameraPosition=camera['position'],comparisonCameraEuler=dict(zip(['x','y','z'],camera['euler'])),comparisonCameraFOV=camera['field_of_view'],comparisonPreflightFrames=0,fitVisiblePixels=False,fitParticleBounds=False)
for capture,label in [(False,'diagnostic'),(True,'cycle')]:
 c=dict(cfg,capture=capture,runId='16122-'+label);(I/'requests'/('16122-'+label+'.json')).write_text(json.dumps(c,ensure_ascii=False,indent=2),encoding='utf-8')
(I/'batch.json').write_text(json.dumps(dict(runs=[dict(id='16122',name='Taxi Lord')],configuration_count=1,appearance_count=1,mode='timeline',comparison_only=True,new_A_B_C=[0,0,0]),ensure_ascii=False,indent=2),encoding='utf-8')
os.link(apk,I/'LwCityOriginal.apk');(I/'input.json').write_text(json.dumps(dict(package='com.tap4fun.lwlight01a1f6a7',revision='V28-original-preflight-clock',sha256=sha(apk)),indent=2),encoding='utf-8')
worker=(S/'lw_city_half_01a1f316/device_batch_internal.py').read_text(encoding='utf-8-sig');assert 'com.tap4fun.lwcityhalf01a1f316' in worker;(I/'device_batch.py').write_text(worker.replace('com.tap4fun.lwcityhalf01a1f316','com.tap4fun.lwlight01a1f6a7'),encoding='utf-8');shutil.copyfile(S/'lw_city_half_01a1f316/png_probe.py',I/'png_probe.py')
for n in ['probe.json','done.json','frames.jsonl']:shutil.copyfile(oldnative/n,T/'旧参照'/n)
mp4=Path(old['original_render_frames_mp4']['path']);assert sha(mp4)==old['original_render_frames_mp4']['sha256'];shutil.copyfile(mp4,T/'旧参照/旧已批MP4.mp4')
cover=Path(row['source']['old_cover']['path']);assert sha(cover)==row['source']['old_cover']['sha256'];shutil.copyfile(cover,T/'旧参照/旧已批封面.gif')
ffprobe=json.loads(subprocess.check_output([shutil.which('ffprobe'),'-v','error','-show_entries','stream=width,height,nb_frames,avg_frame_rate:format=duration','-of','json',str(mp4)],encoding='utf-8'));assert int(ffprobe['streams'][0]['nb_frames'])==220
stage=dict(at=datetime.now().astimezone().isoformat(),id='16122',name='Taxi Lord',owner='01a1f6a7',authority_dispatch='leader23:48补达11:03后续归属',status='原请求和V28输入已备·待合法合批',outside_original_closed154=True,comparison_risk_scope_total=155,all155_wrong_colors_not_asserted=True,source_handoff=str(handoff),source_handoff_sha256=sha(handoff),old_record=str(oldrecord),old_record_sha256=sha(oldrecord),old_capture_request=str(old_request),old_capture_request_sha256=sha(old_request),old_native_job='20261119-192557-e77746',native_input=str(I),APK_sha256=sha(apk),pipeline_sha256=sha(pipeline),native_bundle_count=len(bundles),native_bundle_bytes=bytes_needed,original_bundle_proofs=bundles,fixed_camera=camera,original_preflight_frames=0,expected_native_frames=220,expected_interval_seconds=probe['timelineDuration'],old_reference=dict(kind='旧已批MP4同索引解码有损参照；不是原PNG',MP4=str(T/'旧参照/旧已批MP4.mp4'),sha256=sha(mp4),ffprobe=ffprobe,original_frames_retired=not (oldnative/'frames/frame_000000.png').exists()),adapter_changes=['V28中性白真实主光+LightData/OcclusionProbe，原Shader/材质不改','固定已批cycle机位，非diagnostic机位','fitVisiblePixels/fitParticleBounds=false：旧实际preflight0，新字段若true会新跑预取景，故按旧实际0保时钟，不改资源动画'],source_assets_changed=False,added_autoplay=False,new_AWM_jobs=0,new_encoding_runs=0,new_A_B_C=[0,0,0],wrong_color_proven=False,new_render_completed=False,ready_for_gallery=False,AWM_submission_blocker='只有新增LW1款，另SS940为1款不同宿主；10–20原生打包规则仍生效，不用旧已录补数，等真实未录组或leader尾单例外')
(T/'准备回执.json').write_text(json.dumps(stage,ensure_ascii=False,indent=2),encoding='utf-8')
(T/'README.md').write_text('# Taxi Lord 16122 · 原154之外待核\n\n原源90包、旧220帧/18.3333秒、原机位和预滚0已核。冻结V28 APK/管线已备，无新构建或AWM提交；未证错色/未修复。`准备回执.json`含精确来源与SHA。\n\n原机位来自cycle，不取diagnostic不同机位。禁用新宿主的取景预滚仅为保旧实际0帧；原Timeline/Shader/材质不改。新采集后必须核原Director/Animator时钟、主光与每对象旗标，再看同索引旧新全图/局部。旧PNG已退休，旧MP4参照应标有损，不能写原PNG。\n\n等待合法10–20款合批或leader明确尾单例外；原154按21:13的150替换+3样本+16023保原已收口，16027已批，不能倒回149/2保原历史。单列风险总155≠155全错色。\n',encoding='utf-8')
print(json.dumps(dict(input=str(I),receipt=str(T/'准备回执.json'),bundles=len(bundles),new_AWM_jobs=0,wrong_color_proven=False),ensure_ascii=False))
