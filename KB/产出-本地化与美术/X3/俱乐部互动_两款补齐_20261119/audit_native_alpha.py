"""Compare native SBS against actual alpha WebM before the fixed affine; cache by bytes."""
import json,subprocess,hashlib,numpy as np,cv2
from pathlib import Path
R=Path(__file__).parent;mp=R/'production_manifest.json';out=R/'native_alpha_audit.json';done=json.loads(out.read_text(encoding='utf-8')) if out.exists() else []
for x in json.loads(mp.read_text(encoding='utf-8')):
 sid=x['skin'];act=x['action'];native=Path(x['native_path']);sha=hashlib.sha256(native.read_bytes()).hexdigest()
 if any(r['native_sha256']==sha for r in done):continue
 alpha=R/'samples'/sid/f'{sid}_{act}_alpha.webm' if x['revision']=='approved_sample' else native.parent/f'{sid}_{act}_alpha.webm';assert alpha.exists()
 cap=cv2.VideoCapture(str(native));ok,bgr=cap.read();cap.release();assert ok;rgb=cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB);w=rgb.shape[1]//2;L=cv2.resize(rgb[:,:w],(810,1080),interpolation=cv2.INTER_LANCZOS4).astype(float);A=cv2.resize(rgb[:,w:,0],(810,1080),interpolation=cv2.INTER_LANCZOS4).astype(float)
 raw=subprocess.check_output(['ffmpeg','-v','error','-c:v','libvpx-vp9','-i',str(alpha),'-frames:v','1','-vf','scale=810:1080:flags=lanczos','-f','rawvideo','-pix_fmt','rgba','-']);rgba=np.frombuffer(raw,np.uint8).reshape(1080,810,4).astype(float);a=rgba[:,:,3]/255;edge=(a>.15)&(a<.85);direct=float(np.abs(L-rgba[:,:,:3])[edge].mean());pre=float(np.abs(L-rgba[:,:,:3]*a[:,:,None])[edge].mean());delta=float(np.abs(A-rgba[:,:,3]).mean()/255);assert direct<pre and delta<.025
 done.append({'skin':sid,'action':act,'native':str(native),'native_sha256':sha,'alpha_source':str(alpha),'alpha_source_sha256':hashlib.sha256(alpha.read_bytes()).hexdigest(),'native_alpha_mae_0_1':delta,'straight_rgb_edge_mae':direct,'premultiplied_rgb_edge_mae':pre,'verdict':'true alpha aligned; straight RGB confirmed, no extra unpremultiply'});out.write_text(json.dumps(done,ensure_ascii=False,indent=2),encoding='utf-8');print(sid,act,'alphaDiff',round(delta,6),'straight',round(direct,3),'premul',round(pre,3),flush=True)
