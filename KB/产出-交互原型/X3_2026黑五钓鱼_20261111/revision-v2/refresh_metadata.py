"""Bind the original native book to existing read-only fish/Text exports."""
from pathlib import Path
import json,sys,io,base64,textwrap
from PIL import Image
sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).parent;P=R.parent
REF=Path('C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/钓鱼优化_效果图_20261105')
sys.path.insert(0,str(REF/'图鉴_20261111'))
import build_atlas as a
F=json.loads((P/'fish.json').read_text(encoding='utf-8'))
rows=Path('C:/x3-project/gdconfig/tsv/ActvFishingGameFish__ActvFishingGameFish.tsv').read_text(encoding='utf-8-sig').splitlines()
table={r[0]:dict(zip(rows[5].split('\t'),r)) for l in rows[6:] if (r:=l.split('\t')) and r[0]}
need={table[f['id']]['Desc'] for f in F};texts={}
for line in Path('C:/x3-project/gdconfig/tsv/i18n/Text__Text.tsv').read_text(encoding='utf-8-sig').splitlines():
 key=line.partition('\t')[0]
 if any(k in need for k in key.split('|')):
  r=line.split('\t')
  if len(r)>3:
   for k in key.split('|'):
    if k in need:texts[k]=r[3]
for f in F:
 r=table[f['id']];f.update(desc=texts.get(r['Desc'],''),point=int(r['Point']),minWeight=int(r['MinWeightGram']),maxWeight=int(r['MaxWeightGram']))
(R/'native-fish.json').write_text(json.dumps(F,ensure_ascii=False),encoding='utf-8')
A=json.loads((R/'native-assets.json').read_text(encoding='utf-8'))
def add(k,im):
 b=io.BytesIO();im.save(b,'WEBP',quality=94,method=4);A[k]='data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
for i,(f,row) in enumerate(zip(F,a.FISH)):
 im=a.SHOT.copy();a.right_page(im,row,True);a.m.cover(im,(585,1015,985,1130),color=a.PAGE)
 desc=f['desc'] or f['name']
 for n,line in enumerate(textwrap.wrap(desc,width=15)[:3]):a.m.otext(im,(590,1030+n*30),line,25,fill=a.INK,stroke=(255,245,225),sw=0,anchor='lm')
 add('book_right_'+str(i),im.crop((570,440,1005,1700)).resize((290,840)))
 box=(892,462,1004,570);tile=im.crop(box).convert('L').convert('RGBA');im.alpha_composite(tile,(box[0],box[1]))
 add('book_right_claimed_'+str(i),im.crop((570,440,1005,1700)).resize((290,840)))
(R/'native-assets.json').write_text(json.dumps(A,ensure_ascii=False),encoding='utf-8')
print('Native fish descriptions bound:',len(texts),'of',len(F),'; metadata from current read-only TSV.')
