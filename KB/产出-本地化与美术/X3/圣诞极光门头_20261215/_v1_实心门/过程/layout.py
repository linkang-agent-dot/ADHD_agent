from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
import json,sys
W=Path('过程');D=Path('成品')
def typein(p,x,y,txt,size,col):
 ImageDraw.Draw(p).text((x,y),txt,fill=col,font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',size),anchor='lt')
def contain(a,size,pad=0):
 a=a.convert('RGBA');a=a.crop(a.getchannel('A').point(lambda x:255 if x>=16 else 0).getbbox())
 p=Image.new('RGBA',size)
 a.thumbnail((size[0]-pad*2,size[1]-pad*2),Image.Resampling.LANCZOS)
 p.alpha_composite(a,((size[0]-a.width)//2,(size[1]-a.height)//2));return p
def vs():
 p=Image.new('RGB',(2880,875),'#091524')
 typein(p,52,46,'极光圣夜馆    /    酒馆门头轮廓对照',47,'#f1fbff')
 typein(p,2210,59,'正交相机    ·    水平 28°    俯视 28°',29,'#96c9f5')
 for i,(file,tag) in enumerate([(W/'06.png','Skin06    经典门廊'),(W/'10.png','Skin10    圣诞庆典'),(W/'13.png','Skin13    万圣节'),(D/'render_28_28.png','Skin16    极光圣夜馆')]):
    x=44+i*704
    ImageDraw.Draw(p).rounded_rectangle((x,148,x+678,816),20,fill=('#152638' if i<3 else '#183659'))
    a=contain(Image.open(file),(662,531),6);p.paste(a,(x+8,173),a)
    typein(p,x+32,740,tag,34,'#b5d4ef' if i<3 else '#73f6ea')
 p.save(D/'render_vs.png')
def icon(n):
 if n=='house':src=D/'render_28_28.png'
 else:
    meta=json.loads((W/'gpt'/((('cut_' if n!='bg' else '')+n)+'.json')).read_text('utf8'))
    src=Path(meta['files'][0])
 out={'bg':'img_Activity_xmas26_visit_bg','pack':'img_Activity_xmas26_visit_pack','invite':'icon_global_xmas26_invitation','flooricon':'icon_jiaju_xmas26_1','papericon':'icon_jiaju_xmas26_2','house':'icon_jiaju_xmas26_3'}[n]
 a=Image.open(src)
 if n=='bg':
    a=a.convert('RGB').resize((540,960),Image.Resampling.LANCZOS)
    sky=a.crop((0,52,540,486))
    ice=a.crop((0,486,540,960)).resize((540,526),Image.Resampling.LANCZOS)
    a=Image.new('RGB',(540,960));a.paste(sky,(0,0));a.paste(ice,(0,434))
 else:
    assert 'A' in a.mode
    a=contain(a,(368,260) if n=='pack' else (256,256),5)
 a.save(D/(out+'.png'))
for n in sys.argv[1:]:
 if n=='vs':vs()
 else:icon(n)

