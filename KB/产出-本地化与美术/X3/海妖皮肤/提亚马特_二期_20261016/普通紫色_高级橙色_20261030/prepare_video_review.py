"""Silent review assets. No Unity edits. Keep original model outputs intact."""
from pathlib import Path
import subprocess,json,hashlib,sys
from PIL import Image,ImageDraw,ImageFont
sys.stdout.reconfigure(encoding='utf-8')
p=Path(__file__).resolve().parent
raw=p/'普通待机_v1'/'siren_tiamat_ordinary_epic_idle_v1.mp4'
ordinary=p/'普通待机_v1'/'siren_tiamat_ordinary_epic_idle_v1_noaudio.mp4'
advanced=p/'高级特效强化_v3'/'siren_gold_tiamat_coronation_1_fx_v3_noaudio.mp4'
assert raw.exists() and advanced.exists() and not ordinary.exists()
subprocess.run(['ffmpeg','-v','error','-i',str(raw),'-map','0:v:0','-c:v','copy','-an','-movflags','+faststart',str(ordinary)],check=True)
subprocess.run([sys.executable,r'C:\x3-project\client\Tools\VideoTools\compress_video.py','-i',str(ordinary),'--no-backup'],check=True)
header=p/'高级动态对比_标题.png'
im=Image.new('RGB',(1440,90),(15,20,29));d=ImageDraw.Draw(im);f=ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc',28);small=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',19)
d.text((24,12),'高级版 · 原视频',font=f,fill=(235,218,185));d.text((744,12),'高级版 · 特效强化候选',font=f,fill=(255,177,74));d.text((24,53),'同源人形待机 · 完整构图',font=small,fill=(204,211,222));d.text((744,53),'权杖聚光／金纹流光／尾鳍粒子',font=small,fill=(204,211,222));im.save(header)
source=p.parent/'视频_v1'/'siren_gold_tiamat_coronation_1.mp4'
out=p/'高级版_原片与强化_动态对比_v3.mp4';assert not out.exists()
subprocess.run(['ffmpeg','-v','error','-i',str(source),'-i',str(advanced),'-loop','1','-i',str(header),'-filter_complex','[0:v]fps=24,scale=720:720,setsar=1[a];[1:v]fps=24,scale=720:720,setsar=1[b];[a][b]hstack=inputs=2[body];[2:v]fps=24,format=yuv420p[head];[head][body]vstack=inputs=2,format=yuv420p[out]','-map','[out]','-an','-t','5.041667','-c:v','libx264','-crf','20','-preset','fast','-movflags','+faststart',str(out)],check=True)
reports=[]
for v in [ordinary,advanced,out]:
 info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(v)]));streams=info['streams'];assert all(s['codec_type']!='audio' for s in streams)
 s=next(s for s in streams if s['codec_type']=='video');assert s['codec_name']=='h264' and s['pix_fmt']=='yuv420p' and s['r_frame_rate']=='24/1'
 subprocess.run(['ffmpeg','-v','error','-i',str(v),'-f','null','-'],check=True)
 reports.append({'file':str(v),'sha256':hashlib.file_digest(v.open('rb'),'sha256').hexdigest(),'probe':info,'decode_exit':0,'audio_streams':0})
(p/'静音预览与对比_验证.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps([{'file':r['file'],'sha256':r['sha256']} for r in reports],ensure_ascii=False),flush=True)
