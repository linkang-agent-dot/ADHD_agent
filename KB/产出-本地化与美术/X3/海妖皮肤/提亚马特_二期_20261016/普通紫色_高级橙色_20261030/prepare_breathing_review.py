"""Preserve breathing raw video; create silent native-fps candidate and 3-loop review."""
from pathlib import Path
import subprocess,json,hashlib,cv2,numpy as np,sys
sys.stdout.reconfigure(encoding='utf-8')
p=Path(__file__).resolve().parent/'高级特效强化_v4_呼吸'
raw=p/'siren_gold_tiamat_coronation_1_breathing_v4.mp4'
silent=p/'siren_gold_tiamat_coronation_1_breathing_v4_noaudio.mp4'
review=p/'高级待机_呼吸版_连续3遍预览_v4.mp4'
assert raw.exists() and not silent.exists() and not review.exists()
subprocess.run(['ffmpeg','-v','error','-i',str(raw),'-map','0:v:0','-c:v','copy','-an','-movflags','+faststart',str(silent)],check=True)
subprocess.run(['ffmpeg','-v','error','-stream_loop','2','-i',str(silent),'-map','0:v:0','-c:v','copy','-an','-movflags','+faststart',str(review)],check=True)
cap=cv2.VideoCapture(str(silent));frames=[]
while True:
 ok,f=cap.read()
 if not ok:break
 frames.append(cv2.resize(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(256,256)).astype(np.float32))
cap.release();assert len(frames)>100
adj=[float(np.abs(b-a).mean()) for a,b in zip(frames,frames[1:])]
rows=[]
for file in [silent,review]:
 info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(file)]))
 assert all(s['codec_type']!='audio' for s in info['streams'])
 subprocess.run(['ffmpeg','-v','error','-i',str(file),'-f','null','-'],check=True)
 rows.append({'file':str(file),'sha256':hashlib.file_digest(file.open('rb'),'sha256').hexdigest(),'probe':info,'full_decode_exit':0})
report={'raw_preserved':str(raw),'derived':rows,'loop_luma_MAE_256':float(np.abs(frames[-1]-frames[0]).mean()),'adjacent_median_MAE':float(np.median(adj)),'adjacent_max_MAE':max(adj),'frames':len(frames),'root_visual_review':'原尺寸0/2.5/4.5秒已看，未见顺序游走S光带；权杖顶部与原金鳞纹主要原位亮暗；角色与单尾保持。','visual_status':'候选待用户动态复看，未集成','scope':'仅高级人形待机；不扩大改动其他演出'}
(p/'静音循环预览_验证.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in report.items() if k!='derived'},ensure_ascii=False))
