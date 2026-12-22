"""Local approved V28 encoder with clearly labelled lossy old-MP4 references."""
import json,hashlib,shutil,subprocess,sys,os
from pathlib import Path
from datetime import datetime
D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120/LW新增待核16122_2348');S=Path(__file__).resolve().parent;W=D/'本机编码';assert not W.exists(),'Inspect existing encoding; never overwrite frozen output'
rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
proof=rd(D/'准备回执.json');entry=rd(D/'jobs.json')['jobs']['Taxi16122'];N=D/'原生作业'/entry['job']/'out';rec=rd(N/'receipt.json');assert rec['uninstall']=='Success' and not rec['viewer_present_after'] and not rec['game_client_installed'];assert rec['runs'][0]['captured']
assert min(shutil.disk_usage(x+':/').free for x in 'CDE')>=5*2**30
old=rd(Path(proof['old_record']));oldprobe=rd(D/'旧参照/probe.json');q=N/'16122/cycle';probe=rd(q/'probe.json');times=[json.loads(x) for x in (q/'frames.jsonl').read_text().splitlines()];oldtimes=[json.loads(x) for x in (D/'旧参照/frames.jsonl').read_text().splitlines()];assert len(times)==len(oldtimes)==220
for key in ['particles','animators','directors','preflightFrames','framesWritten','missingScripts','timelineDuration','timelinePlaybackState','timelineWrap']:assert oldprobe[key]==probe[key],key
director_error=max(abs(r['originalDirectorStates'][0]['time']-r['time_seconds']) for r in times);assert director_error<.02
legacy=Path(proof['old_reference']['MP4']);assert sha(legacy)==proof['old_reference']['sha256']
W.mkdir();(W/'native/out').mkdir(parents=True);os.link(N/'receipt.json',W/'native/out/receipt.json');shutil.copytree(N/'16122',W/'native/out/16122',copy_function=os.link)
shutil.copy2(D/'native_input/requests/16122-cycle.json',W/'capture_request.json');shutil.copy2(D/'旧参照/frames.jsonl',W/'old_frames.jsonl');(W/'old_reference').mkdir();indices=[0,110,219]
for i in indices:
 run=subprocess.run([shutil.which('ffmpeg'),'-nostdin','-hide_banner','-loglevel','error','-i',str(legacy),'-vf',f'select=eq(n\\,{i})','-vsync','0','-frames:v','1',str(W/'old_reference'/f'frame_{i:06d}.png')],capture_output=True,encoding='utf-8',errors='replace');assert run.returncode==0,run.stderr
meta=dict(id='16122',name='Taxi Lord',old={k:old[k] for k in ['key','camera','cover','original_frames']},old_manifest=proof['old_record'],frame_count=220,expected_missing_scripts=oldprobe['missingScripts'],selected_frames=indices,duration=proof['expected_interval_seconds'],cover_start=float(old['cover_excerpt_start_seconds']),source_job=entry['job'],apk_sha256=proof['APK_sha256'])
meta['old']['original_frames']=dict(old['original_frames'],retired=True,not_available_as_comparison=True,comparison_used='旧已批MP4同索引解码有损参照')
(W/'metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8');shutil.copyfile(S/'lw_half_gif_codec_01a1f316_20261119.py',W/'lw_codec.py')
source=(S/'lw_light_sprint_encode_worker_01a1f6a7.py').read_text(encoding='utf-8-sig');start=source.index("sys.stdout.reconfigure(encoding='utf-8');deps=");end=source.index('import numpy as np');code=source[:start]+"sys.stdout.reconfigure(encoding='utf-8');sys.path.insert(0,'D:/gamelab_cache/tools/python-libs')\n"+source[end:]
code=code.replace("str(Path('tools/ffmpeg.exe').resolve())","shutil.which('ffmpeg')").replace("+' 旧 / V28（同机位同原帧）'","+' 旧=有损MP4解码参照 / V28（同机位同索引帧）'")
assert '旧=有损MP4解码参照' in code;compile(code,str(W/'encode_local.py'),'exec');(W/'encode_local.py').write_text(code,encoding='utf-8')
began=datetime.now().astimezone().isoformat();run=subprocess.run([sys.executable,'-X','utf8','encode_local.py'],cwd=W,capture_output=True,encoding='utf-8',errors='replace',timeout=1200)
process=dict(started=began,ended=datetime.now().astimezone().isoformat(),exit_code=run.returncode,stdout=run.stdout,stderr=run.stderr,original_encoder_sha256=sha(S/'lw_light_sprint_encode_worker_01a1f6a7.py'),local_encoder_sha256=sha(W/'encode_local.py'),adaptation='Existing numpy/Pillow+local ffmpeg; lossy-reference label. Native RGB, timing, all-frame edge/magenta/material gates and GIF codec unchanged.',AWM_encode_jobs=0)
(W/'process.json').write_text(json.dumps(process,ensure_ascii=False,indent=2),encoding='utf-8');assert run.returncode==0,run.stderr[-1500:]
m=rd(W/'out/manifest.json')
for k in ['cover','detail','mp4','original_frames','comparison','cover_decoded']:
 p=W/'out'/m[k]['path'];assert sha(p)==m[k]['sha256'];m[k]['path']=str(p)
m.update(at=datetime.now().astimezone().isoformat(),outside_original_closed154=True,old_reference_kind='旧=有损MP4解码参照',old_reference_MP4=dict(path=str(legacy),sha256=sha(legacy)),old_original_PNG_recovered=False,native_Director_clock_max_error_seconds=director_error,old_per_component_clock_metadata_available=False,old_new_component_clock_equivalence_not_asserted=True,old_probe_component_counts_and_timeline_settings_match=True,original_154_reopened=False)
(W/'local_manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');entry.update(released=True,native_captured=True,matches=True,result=str(N.parent),receipt_sha256=sha(N/'receipt.json'));(D/'jobs.json').write_text(json.dumps(dict(jobs=dict(Taxi16122=entry)),ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(dict(id='16122',manifest=str(W/'local_manifest.json'),cover_bytes=m['cover']['bytes'],frames=m['frames'],director_clock_error=director_error,visual_review_pending=True),ensure_ascii=False))
