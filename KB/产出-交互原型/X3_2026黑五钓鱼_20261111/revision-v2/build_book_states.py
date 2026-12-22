"""Native atomic fish-cell states: discovery identity is independent of collection count."""
from pathlib import Path
import sys,json,base64,io
from PIL import Image,ImageDraw
sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).parent
REF=Path('C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/钓鱼优化_效果图_20261105')
sys.path.insert(0,str(REF/'图鉴_20261111'))
import build_atlas as a
A=json.loads((R/'native-assets.json').read_text(encoding='utf-8'));B={}
def add(k,im):
 b=io.BytesIO();im.save(b,'WEBP',quality=94,method=4);B[k]='data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
for key,value in A.items():
 if key.startswith('book_left_'):
  im=Image.open(io.BytesIO(base64.b64decode(value.split(',')[1]))).convert('RGBA')
  # Exact original left_page data region, measured by the existing source renderer.
  ImageDraw.Draw(im).rectangle((18,66,286,604),fill=a.PAGE)
  add(key.replace('book_left_','book_shell_'),im)
for i,row in enumerate(a.FISH):
 for state in ['unknown','new','claimed']:
  im=Image.new('RGBA',(176,195),a.PAGE)
  card=a.fish_card(row,state!='unknown',dot=state=='new');im.alpha_composite(card,(10,0))
  a.m.otext(im,(88,172),row[2] if state!='unknown' else '？？？',26,fill=a.INK,stroke=(255,245,225),sw=0)
  add(f'book_cell_{i}_{state}',im.resize((118,130)))
(R/'book-state-assets.json').write_text(json.dumps(B,ensure_ascii=False),encoding='utf-8')
print('Native book state modules',len(B),sum(map(len,B.values())),'encoded bytes')
