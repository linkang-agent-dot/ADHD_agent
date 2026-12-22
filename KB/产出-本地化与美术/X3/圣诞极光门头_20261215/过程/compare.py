from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
D=Path('成品');B=Path('_v2_木板亮色/成品');W=Path('过程')
im=Image.new('RGB',(1680,1550),'#132039')
def text(x,y,msg,size):
 ImageDraw.Draw(im).text((x,y),msg,font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',size),fill='#d7f4ff')
def draw(src,x,y,w,h):
 a=Image.open(src).convert('RGBA');a=a.crop(a.getbbox());a.thumbnail((w,h),Image.Resampling.LANCZOS);im.paste(a,(x+(w-a.width)//2,y+(h-a.height)//2),a)
for i,r in enumerate((B,D)):
 x=24+i*836
 text(x,20,['V2   木板亮色','V3   门洞落地  ·  保留窗光'][i],31)
 draw(r/'render_28_28.png',x,78,794,586)
 draw(r/'img_Activity_xmas26_visit_bg.png',x,685,305,534)
 draw(r/'img_Activity_xmas26_visit_pack.png',x+338,680,438,275)
 draw(r/'icon_jiaju_xmas26_3.png',x+368,949,350,258)
 for j,f in enumerate(['Door_Skin16','Wall_Column_Skin16','Floor_15','wallpaper_Base_15']):draw(r/('Furniture_'+f+'.png'),x+j*201,1250,192,192)
text(26,1470,'同机位、同一亮度校准曲线    /    下排为贴图原色，窗光、琉璃穹顶与雪晶徽独立保护',26)
im.save('调暗前后.png')
im.resize((1100,1015),Image.Resampling.LANCZOS).save(W/'comparison_small.png')
p=Image.new('RGB',(1300,895),'#26354b')
for f,x,y,w,h in [('render_0_0',0,0,625,500),('render_28_28',645,0,630,500),('render_tavern',0,530,1300,340)]:
 a=Image.open(D/(f+'.png'));a=a.crop(a.getbbox());a.thumbnail((w,h));p.paste(a,(x,y),a)
p.save(W/'review_final.png')
