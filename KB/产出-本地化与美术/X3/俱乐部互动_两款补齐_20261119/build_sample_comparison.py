from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import subprocess,json
R=Path(__file__).parent;F=R/'references';O=R/'review';O.mkdir(exist_ok=True);font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',24);small=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',18)
for sid,group,ref,title in [('103603','1036','103602','哈妮黑金染色'),('101705','1017','101704','窖藏侍酒师·赛米拉')]:
 old=Image.open(F/f'RoleF{group}_{ref}_idle_sbs_0.00.png');old=old.crop((0,0,old.width//2,old.height)).resize((600,800),Image.Resampling.LANCZOS)
 raw=R/'samples'/sid/f'{sid}_idle_raw.mp4';new=O/f'{sid}_new_firstframe.png';subprocess.run(['ffmpeg','-y','-loglevel','error','-i',str(raw),'-frames:v','1',str(new)],check=True);im=Image.open(new).resize((600,800),Image.Resampling.LANCZOS)
 sheet=Image.new('RGB',(1200,900),'#f7f3ea');d=ImageDraw.Draw(sheet);d.text((20,12),f'现役同英雄皮肤 {ref} · idle首帧',font=font,fill='#1e3536');d.text((620,12),f'{sid} {title} · 新样片首帧',font=font,fill='#1e3536');sheet.paste(old,(0,60));sheet.paste(im,(600,60));d.text((20,868),'仅对照取景与造型；右侧目前为生成源片，透明SBS处理中。',font=small,fill='#5c6461');sheet.save(O/f'{sid}_同英雄首帧并排_源片.png')
print(str(O))
