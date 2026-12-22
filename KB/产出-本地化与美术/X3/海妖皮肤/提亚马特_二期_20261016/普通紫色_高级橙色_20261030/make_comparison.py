"""Place complete source artworks side by side; preserve originals and proportions."""
from pathlib import Path
import json,hashlib
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parent
sources=[p/'ordinary_epic_candidate_v1.png',p.parent/'设计稿_v3_加冕'/'03_human_idle_v2.png']
out=p/'普通版_高级版_完整原图对比_v1.png'
assert not out.exists()
w,h=780,975;pad,gap,top,bottom=30,24,130,86
canvas=Image.new('RGB',(w*2+pad*2+gap,top+h+bottom),(15,20,29));d=ImageDraw.Draw(canvas)
font=ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc',35)
small=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',23)
rows=[]
for i,(src,title,sub,color) in enumerate(zip(sources,['普通版 · 紫色品质','高级版 · 橙色品质'],['阶段奖励｜静态首稿，待定稿','排行榜奖励｜现有形象，特效待强化'],[(190,137,249),(255,177,74)])):
 x=pad+i*(w+gap)
 d.rounded_rectangle((x,24,x+w,103),12,fill=(27,34,46))
 d.text((x+20,29),title,font=font,fill=color)
 d.text((x+20,74),sub,font=small,fill=(204,211,222))
 im=Image.open(src).convert('RGB');size=im.size;im.thumbnail((w,h),Image.Resampling.LANCZOS)
 canvas.paste(im,(x+(w-im.width)//2,top+(h-im.height)//2))
 d.text((x+10,top+h+18),'简冠简肩饰 · 深紫衣料 · 收敛金饰' if i==0 else '加冕金冠 · 黑金鳞甲 · 丰富金饰',font=small,fill=(215,221,231))
 rows.append({'source':str(src),'sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'source_size':size,'display_size':im.size,'operation':'aspect-preserving resize; no crop; no repaint'})
canvas.save(out)
out.with_suffix('.json').write_text(json.dumps({'output':str(out),'sources':rows,'advanced_effect_revision_included':False,'ordinary_approved':False},ensure_ascii=False,indent=2),encoding='utf-8')
print(out)
