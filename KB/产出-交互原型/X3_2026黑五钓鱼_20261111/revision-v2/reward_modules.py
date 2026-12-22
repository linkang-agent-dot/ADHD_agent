"""Approved after.png composition: retain full native modules; no new art generation."""
from pathlib import Path
import base64,io,json
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from quality_modules import load_palette,tint_frame
ROOT=Path(__file__).parent
FONT=Path('C:/x3-project/client/Assets/Res/UI/Font/P2Burbank.ttf')

def add_reward_modules(assets,fish):
 def store(key,im):
  if key in ['harvest_gold','harvest_purple','harvest_coin','harvest_bait']:im.thumbnail((208,208),Image.Resampling.LANCZOS)
  buf=io.BytesIO();im.save(buf,'WEBP',quality=94,method=4);assets[key]='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()
 def load(key):return Image.open(io.BytesIO(base64.b64decode(assets[key].split(',')[1]))).convert('RGBA')
 def fit(im,box):
  im=im.copy();im.thumbnail(box,Image.Resampling.LANCZOS);return im
 def label(im,xy,text,size,fill,stroke,width,anchor='mm'):
  ImageDraw.Draw(im).text(xy,text,font=ImageFont.truetype(str(FONT),size),fill=fill,stroke_width=width,stroke_fill=stroke,anchor=anchor)
 client=Path('C:/x3-project/client/Assets/Res/UI')
 for key,path in [('harvest_gold',client/'Spirits/CommonNew/img_cm_bg_iconkuang_gold.png'),('harvest_purple',client/'Spirits/CommonNew/img_cm_bg_Purple.png'),('harvest_coin',client/'Sprite/FishingGame/151104017.png'),('harvest_bait',client/'Sprite/FishingGame/FishingBait.png')]:store(key,Image.open(path).convert('RGBA'))
 tray=load('wood').transpose(Image.Transpose.ROTATE_90);sw,sh=tray.size;panel=Image.new('RGBA',(654,190))
 for a,b,c,d in [(0,16,0,16),(16,sw-16,16,638),(sw-16,sw,638,654)]:
  for e,f,g,h in [(0,16,0,16),(16,sh-16,16,174),(sh-16,sh,174,190)]:panel.alpha_composite(tray.crop((a,e,b,f)).resize((d-c,h-g),Image.Resampling.LANCZOS),(c,g))
 store('harvest_tray',panel)
 frame=Image.open(ROOT/'reward-extract/reward_empty_frame_final.png').convert('RGBA').resize((320,409),Image.Resampling.LANCZOS)
 caption_stats=[]
 for f in fish:
  for first in [0,1]:
   card=tint_frame(frame,f['quality']);icon=fit(load('fish'+f['id']),(222,234));card.alpha_composite(icon,((320-icon.width)//2,74+(234-icon.height)//2))
   if not first:
    # Measure actual parchment pixels under solid glyph cores, not an ideal swatch.
    mask=Image.new('L',card.size,0);ImageDraw.Draw(mask).text((160,352),f['name'],font=ImageFont.truetype(str(FONT),29),fill=255,anchor='mm')
    def luminance(rgb):
     values=[v/255 for v in rgb[:3]]
     return sum(w*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4)for w,v in zip([.2126,.7152,.0722],values))
    ink=luminance((82,46,18));ratios=[(luminance(rgb)+.05)/(ink+.05)for rgb,a in zip(card.getdata(),mask.getdata())if a>250]
    caption_stats.append({'fish':f['id'],'name':f['name'],'quality':f['quality'],'ink':'#522E12','sample':'actual card parchment under fully covered caption glyphs, before WebP encoding/rotation','min_ratio':round(min(ratios),3),'median_ratio':round(sorted(ratios)[len(ratios)//2],3)})
   label(card,(160,352),f['name'],29,(82,46,18),(250,231,179),1)
   if first:label(card,(60,43),'NEW!',39,(255,116,46),(255,248,217),3)
   card=card.rotate(5,Image.Resampling.BICUBIC,expand=True);pos=(200-card.width//2,230-card.height//2);shadow=Image.new('RGBA',card.size);shadow.putalpha(card.getchannel('A').point(lambda a:round(a*.6)));shadow=shadow.filter(ImageFilter.GaussianBlur(10));module=Image.new('RGBA',(400,460));module.alpha_composite(shadow,(pos[0],pos[1]+8));module.alpha_composite(card,pos);store(f"harvest_card_{f['id']}_{first}",module)
 report=ROOT.parent/'reports/quality-colors/caption-contrast.json'
 report.write_text(json.dumps(caption_stats,ensure_ascii=False,indent=2),encoding='utf-8')
