"""Render complete native target-column states with the actual sea fish IDs."""
from pathlib import Path
import sys,json,io,base64,importlib
from PIL import Image
sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).parent
REF=Path('C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/钓鱼优化_效果图_20261105')
sys.path.insert(0,str(REF/'v2.6_20261110'))
import build_v26 as v
sys.path.insert(0,str(REF/'图鉴_20261111'))
import build_atlas as a
m=v.m;orig_text=m.otext
def text(im,xy,s,*args,**kw):
 if im.size==(108,466) and xy[1] in [62,106]:return
 if s=='待定':return
 orig_text(im,xy,s,*args,**kw)
m.otext=text;m.tag_mock=lambda *args,**kw:None
B={}
def add(k,im):
 buf=io.BytesIO();im.save(buf,'WEBP',quality=94,method=4)
 B[k]='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()
# Replace the whole target module at its original source-defined rectangle.
v.tab_bar_no_rank=lambda im:None
v.v25.target_column=lambda *args,**kw:Image.new('RGBA',(108,466))
chrome=Image.new('RGBA',(720,1280));v.chrome(chrome,hit=(False,False,False),coin='',bait='')
add('native_main',chrome)
importlib.reload(v.v25)
for group in range(32):
 def cards(hit,size):
  out=[]
  for j,h in enumerate(hit):
   card=a.fish_card(a.FISH[(6+group*3+j)%32],True,dot=False).resize((size,size),Image.Resampling.LANCZOS)
   if h:
    card.alpha_composite(m.rounded(Image.new('RGBA',card.size,(0,0,0,120)),6))
    ck=m.CHECK.resize((round(size*.72),round(size*.62)),Image.Resampling.LANCZOS)
    card.alpha_composite(ck,((size-ck.width)//2,(size-ck.height)//2))
   out.append(card)
  return out
 v.v22._cards=cards
 for mask in range(8):add(f'target_{group}_{mask}',v.v25.target_column(tuple(bool(mask&(1<<i)) for i in range(3))))
# Render each complete ownership page: erase old prices using the original
# relabel helper, and make the next eligible column visibly purchasable.
A=json.loads((R/'native-assets.json').read_text(encoding='utf-8'))
rod=Image.open(io.BytesIO(base64.b64decode(A['native_rod0'].split(',')[1]))).convert('RGBA')
gold=rod.crop((42,1024,232,1088))
for state in range(4):
 page=rod.copy()
 for i,x in enumerate([42,264,488]):
  button=gold.copy()
  if i!=state:button=button.convert('L').convert('RGBA')
  page.alpha_composite(button,(x,1024))
  m.relabel_btn(page,(x+36,1030,x+158,1076),'已解锁' if i<state else ['$4.99','$19.99','$49.99'][i],x+14,size=30)
 if state:
  box=(158,1152,588,1238);button=page.crop(box).convert('L').convert('RGBA');page.alpha_composite(button,(box[0],box[1]))
 add('native_rod'+str(state),page)
for on in [False,True]:
 button=v.v21.multi_btn('跳过',60)
 if on:
  check=m.AUTO_MARK.resize((21,18),Image.Resampling.LANCZOS);button.alpha_composite(check,(38,0))
 add('native_skip'+str(int(on)),button)
for n in range(21):
 button=v.v22.shell_btn()
 # Same original badge content slot; preserve its circular art/outer border.
 m.cover(button,(74,7,97,31),src_box=(68,12,71,24))
 orig_text(button,(84,21),str(n),22,fill=(255,245,220),stroke=(99,25,17),sw=1)
 add('native_shell'+str(n),button)
(R/'target-assets.json').write_text(json.dumps(B,ensure_ascii=False),encoding='utf-8')
print('Native target states',len(B))
