from PIL import Image,ImageDraw,ImageFont,ImageOps
from pathlib import Path
p=Path(__file__).resolve().parent
o=p/'交付'
shots=o/'原始竖屏'
ims=[Image.open(p.parent/'marref.png')]+[Image.open(next(shots.glob('%02d_*'%i))) for i in range(1,6)]
font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',30)
small=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',21)
out=Image.new('RGB',(1440,1600),'#08172a')
draw=ImageDraw.Draw(out)
draw.text((35,22),'玛琳娜    /    星光全垒打      33',fill='#ffdc82',font=font)
draw.text((35,74),'按头顶至下巴等高裁切，保留原色。原皮肤为参考图，其余为 Unity GameView 实录。',fill='white',font=small)
for i,(im,(cx,y,h),name) in enumerate(zip(ims,[(96,15,45),(151,210,61),(138,65,63),(168,94,104),(154,58,146),(140,29,152)],['运动原皮肤','球场待机','获得皮肤','耳语近景','摘帽正脸','递帽'])):
 scale=im.width/(225 if i==0 else 450 if i==1 else 270)
 if i==0:scale=im.height/300
 a=im.convert('RGBA');b=Image.new('RGBA',a.size,'#193452');b.alpha_composite(a);b=b.convert('RGB')
 box=tuple(round(v*scale) for v in (cx-h*.85,y-h*.08,cx+h*.85,y+h*2.35))
 x=30+i%3*465;top=120+735*(i//3)
 out.paste(b.crop(box).resize((448,640),Image.Resampling.LANCZOS),(x,top))
 draw.text((x,top+650),str(i+1).zfill(2)+'    '+name,fill='#ffdc82',font=font)
out.save(o/'等头高对照.png')
out.thumbnail((840,680));out.save(p/'compare-thumb.jpg',quality=92)
