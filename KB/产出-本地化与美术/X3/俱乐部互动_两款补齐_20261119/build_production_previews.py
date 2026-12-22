import cv2,json,subprocess
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).parent;F=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',21);small=ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf',13)
for x in json.loads((R/'production_manifest.json').read_text(encoding='utf-8')):
 sid=x['skin'];act=x['action'];out=R/'batch_qa'/sid/act;preview=out/'preview.mp4'
 stamp=out/'preview_source_sha.json'
 if preview.exists() and stamp.exists() and json.loads(stamp.read_text(encoding='utf-8')).get('sha256')==x['sha256']:continue
 fc='[0:v]split=2[c][a];[c]crop=810:1080:0:0,format=rgb24[rgb];[a]crop=810:1080:810:0,format=gray[alpha];[rgb][alpha]alphamerge[fg];color=c=0xB99A78:s=810x1080:r=30[bg];[bg][fg]overlay=shortest=1:format=auto,format=yuv420p[v]';subprocess.run(['ffmpeg','-y','-v','error','-i',x['path'],'-filter_complex',fc,'-map','[v]','-an','-c:v','libx264','-crf','18','-movflags','+faststart',str(preview)],check=True)
 cap=cv2.VideoCapture(str(preview));n=int(cap.get(cv2.CAP_PROP_FRAME_COUNT));grid=Image.new('RGB',(1080,1224),'#eee9dc');d=ImageDraw.Draw(grid)
 for j,k in enumerate(range(0,n,15)):
  cap.set(cv2.CAP_PROP_POS_FRAMES,k);ok,bgr=cap.read();assert ok;im=Image.fromarray(cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB)).resize((270,360),Image.Resampling.LANCZOS);xx=(j%4)*270;yy=(j//4)*408;grid.paste(im,(xx,yy+30));d.text((xx+4,yy+5),f'{sid} {act} {k/30:.2f}s',font=small,fill='#222')
 cap.release();grid.save(out/'full_clip_2fps.jpg',quality=93)
 if act=='idle':
  hero='1036' if sid=='103603' else '1017';ref='103602' if sid=='103603' else '101704';c=cv2.VideoCapture(str(R/'reference_actions'/f'RoleF{hero}_{ref}_idle_sbs.mp4'));ok,bgr=c.read();c.release();assert ok;rgb=cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB);w=rgb.shape[1]//2;old=Image.fromarray(rgb[:,:w]).resize((600,800),Image.Resampling.LANCZOS);new=Image.open(out/'frame_000.png').resize((600,800),Image.Resampling.LANCZOS);im=Image.new('RGB',(1200,880),'#eee9dc');draw=ImageDraw.Draw(im);draw.text((15,8),f'现役 {ref} · idle首帧',font=F,fill='#222');draw.text((615,8),f'{sid} · 新idle首帧（脚底已校准）',font=F,fill='#222');im.paste(old,(0,50));im.paste(new,(600,50));im.save(out/'compared_to_current.png')
 stamp.write_text(json.dumps({'sha256':x['sha256'],'fps':30}),encoding='utf-8')
 print(sid,act,'preview/contact ready')
