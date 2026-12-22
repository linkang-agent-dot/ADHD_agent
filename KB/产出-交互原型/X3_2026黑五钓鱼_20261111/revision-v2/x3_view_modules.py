"""X3-native components reused from the user-approved pageant prototype and frozen DKs."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,io,base64,sys
ROOT=Path(__file__).parent;REPORT=ROOT.parent/'reports/x3-subviews'
def add_x3_modules(assets,fish):
 model=json.loads((ROOT/'x3-model.json').read_text(encoding='utf-8'));native=json.loads((REPORT/'pageant-reusable-assets.json').read_text(encoding='utf-8'));dk=json.loads((REPORT/'dk-assets.json').read_text(encoding='utf-8'));proof=[]
 for key,value in native.items():assets['x3_'+key]=value
 def store(key,im):
  b=io.BytesIO();im.save(b,'WEBP',quality=94,method=4);assets[key]='data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
 sys.path.insert(0,'C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/钓鱼优化_效果图_20261105/v2.6_20261110')
 import build_v26 as target_source
 old_cards=target_source.v22._cards;old_text=target_source.m.otext
 target_source.v22._cards=lambda *args:[]
 def fixed_text(im,xy,s,*args,**kw):
  if im.size==(108,466) and xy[1]in[62,106]:return
  return old_text(im,xy,s,*args,**kw)
 target_source.m.otext=fixed_text
 store('x3_target_base',target_source.v25.target_column((False,False,False)))
 target_source.v22._cards=old_cards;target_source.m.otext=old_text
 for key,name in [('x3_progress_bg','img_TXDS_jindutiao2.png'),('x3_progress_fill','img_TXDS_jindutiao1.png')]:
  store(key,Image.open(Path('C:/x3-project/client/Assets/Res/UI/Spirits/WorldTend')/name).convert('RGBA'))
 model['itemAssets']={};missing=[]
 for itemid,item in model['items'].items():
  if itemid=='52003':model['itemAssets'][itemid]='token52003';proof.append({'item':itemid,'dk':item['DK_Icon'],'path':'existing frozen atlas_icons.tsv item52003 asset'});continue
  key=item.get('DK_Icon','').removeprefix('DK_');path=dk.get(key,{}).get('path')
  if path and Path(path).exists():
   im=Image.open(path).convert('RGBA');im.thumbnail((320,320),Image.Resampling.LANCZOS);store('x3_item_'+itemid,im);model['itemAssets'][itemid]='x3_item_'+itemid;proof.append({'item':itemid,'dk':key,'path':path})
  else:missing.append({'item':itemid,'dk':key})
 for i in range(6):
  path=dk['Bg_CM_Item'+str(i)]['path'];store('x3_item_frame_'+str(i),Image.open(path).convert('RGBA'))
 # BtnBook Icon / DeckBacking / Text proportions from the frozen main prefab.
 proofbook=json.loads((REPORT/'book-entry-proof.json').read_text(encoding='utf-8'));sprites=proofbook['sprites'];font=ImageFont.truetype('C:/x3-project/client/Assets/Res/UI/Font/P2Burbank.ttf',24)
 book=Image.new('RGBA',(150,200));back=Image.open(sprites['b8be898a334814a4cba4513b3a05795b']).convert('RGBA');book.alpha_composite(back.resize((120,130),Image.Resampling.LANCZOS),(15,5));icon=Image.open(sprites['3ea63485cd9134b4f90d56dd640a689a']).convert('RGBA');book.alpha_composite(icon.resize((72,72),Image.Resampling.LANCZOS),(39,34));ImageDraw.Draw(book).text((75,162),'图鉴',font=font,fill='#fff1d2',stroke_width=2,stroke_fill='#3e200c',anchor='mm');store('native_book_entry',book)
 # Preserve approved full A pig/base at the native Monopoly Pig/bg and Pig/img relative rects.
 art=Path('C:/ADHD_agent/KB/产出-本地化与美术/X3/钓鱼_阿米娜钓鱼大师_20261106/落地进游戏_20261110/存钱罐底座_20261111');base=Image.open(art/'img_fishing_piggy_base.png').convert('RGBA');pig=Image.open(art/'钓鱼猪/img_fishing_piggy_pig.png').convert('RGBA');module=Image.new('RGBA',(946,955));module.alpha_composite(base.resize((946,955),Image.Resampling.LANCZOS));module.alpha_composite(pig,(230,320));module.thumbnail((630,640),Image.Resampling.LANCZOS);store('x3_piggy_hero',module)
 (REPORT/'used-native-item-assets.json').write_text(json.dumps({'items':proof,'unresolved':missing,'reference':'pageant-reusable-assets.json; dk-assets.json; frozen source pointers'},ensure_ascii=False,indent=2),encoding='utf-8');model['missingItemIcons']=missing;return model
