import json,subprocess,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).parent;O=R/'review';font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',24);small=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',18)
rows=json.loads((R/'sample_validation.json').read_text(encoding='utf-8'));assert len(rows)==2
for row in rows:
 sid=row['skin'];group,ref,title=('1036','103602','哈妮黑金染色') if sid=='103603' else ('1017','101704','窖藏侍酒师·赛米拉');native=Path(row['path']);old=Image.open(R/'references'/f'RoleF{group}_{ref}_idle_sbs_0.00.png');old=old.crop((0,0,old.width//2,old.height)).resize((600,800),Image.Resampling.LANCZOS);new=Image.open(O/f'{sid}_black_0.00.png').resize((600,800),Image.Resampling.LANCZOS)
 sheet=Image.new('RGB',(1200,900),'#f7f3ea');d=ImageDraw.Draw(sheet);d.text((20,12),f'现役同英雄皮肤 {ref} · idle首帧',font=font,fill='#1e3536');d.text((620,12),f'{sid} {title} · 新SBS首帧',font=font,fill='#1e3536');sheet.paste(old,(0,60));sheet.paste(new,(600,60));d.text((20,868),'新样片已透明合成到黑底；仅审样，未覆盖客户端。',font=small,fill='#5c6461');sheet.save(O/f'{sid}_同英雄首帧并排_SBS.png')
 preview=O/f'{sid}_idle_审样预览.mp4';fc='[0:v]split=2[c][a];[c]crop=810:1080:0:0,format=rgb24[rgb];[a]crop=810:1080:810:0,format=gray[alpha];[rgb][alpha]alphamerge[fg];color=c=0xB99A78:s=810x1080:r=24[bg];[bg][fg]overlay=shortest=1:format=auto,format=yuv420p[v]'
 subprocess.run(['ffmpeg','-y','-v','error','-i',str(native),'-filter_complex',fc,'-map','[v]','-an','-c:v','libx264','-crf','18','-movflags','+faststart',str(preview)],check=True)
 # Three backgrounds / five times contact sheet. Full-size originals remain next to it.
 grid=Image.new('RGB',(810,1860),'#eee8dc');gd=ImageDraw.Draw(grid)
 for y,t in enumerate([0,1.25,2.5,3.75,4.9]):
  for x,bg in enumerate(['black','white','warm']):
   im=Image.open(O/f'{sid}_{bg}_{t:.2f}.png').resize((270,360),Image.Resampling.LANCZOS);grid.paste(im,(x*270,y*372+12));gd.text((x*270+4,y*372),f'{t}s {bg}',font=ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf',11),fill='#777')
 grid.save(O/f'{sid}_透明五帧三底.jpg',quality=92);row['review_preview']=str(preview);row['comparison']=str(O/f'{sid}_同英雄首帧并排_SBS.png');row['leader_approval']='pending';row['visual_note']='造型与道具保留，可送审' if sid=='103603' else '造型与杯瓶保留，闭眼停留偏长，建议leader确认是否返修'
(R/'sample_review_manifest.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');print('review files ready',len(rows))
