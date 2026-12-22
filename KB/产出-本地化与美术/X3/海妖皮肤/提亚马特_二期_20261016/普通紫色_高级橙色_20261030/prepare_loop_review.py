"""Create silent native-frame review and repeat-preview from an immutable MP4."""
from pathlib import Path
import argparse,subprocess,json,hashlib,cv2,numpy as np,sys
sys.stdout.reconfigure(encoding='utf-8')
a=argparse.ArgumentParser();a.add_argument('source',type=Path);a.add_argument('--title',required=True);a.add_argument('--loops',type=int,default=3);args=a.parse_args()
raw=args.source;assert raw.is_file() and args.loops>0
silent=raw.with_name(raw.stem+'_noaudio.mp4');review=raw.parent/(args.title+'_连续'+str(args.loops)+'遍预览.mp4')
assert not silent.exists() and not review.exists()
subprocess.run(['ffmpeg','-v','error','-i',str(raw),'-map','0:v:0','-c:v','copy','-an','-movflags','+faststart',str(silent)],check=True)
subprocess.run(['ffmpeg','-v','error','-stream_loop',str(args.loops-1),'-i',str(silent),'-map','0:v:0','-c:v','copy','-an','-movflags','+faststart',str(review)],check=True)
rows=[]
for file in [silent,review]:
 info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(file)]));assert all(s['codec_type']!='audio' for s in info['streams'])
 subprocess.run(['ffmpeg','-v','error','-i',str(file),'-f','null','-'],check=True)
 rows.append({'file':str(file),'sha256':hashlib.file_digest(file.open('rb'),'sha256').hexdigest(),'probe':info,'full_decode_exit':0})
c=cv2.VideoCapture(str(silent));frames=[]
while True:
 ok,f=c.read()
 if not ok:break
 frames.append(cv2.resize(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(256,256)).astype(np.float32))
c.release();assert len(frames)>1
adj=[float(np.abs(b-a).mean()) for a,b in zip(frames,frames[1:])]
report={'raw_preserved':str(raw),'derived':rows,'loop_luma_MAE_256':float(np.abs(frames[-1]-frames[0]).mean()),'adjacent_median_MAE':float(np.median(adj)),'adjacent_max_MAE':max(adj),'frames':len(frames),'visual_status':'candidate_pending_user_playback_not_integrated'}
raw.with_name(raw.stem+'_静音预览验证.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'silent':str(silent),'review':str(review),'loop_MAE':report['loop_luma_MAE_256'],'frames':len(frames)},ensure_ascii=False))
