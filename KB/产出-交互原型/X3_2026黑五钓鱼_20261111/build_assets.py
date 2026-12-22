from pathlib import Path
import sys, io, json, base64, re
from PIL import Image
sys.stdout.reconfigure(encoding='utf-8')
ROOT=Path(__file__).parent
REF=Path('C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/钓鱼优化_效果图_20261105')
sys.path.insert(0,str(REF/'v2.6_20261110'))
import build_v26 as v
m=v.m
ASSETS={}
def add(name,im,photo=False):
    b=io.BytesIO()
    if photo: im.convert('RGB').save(b,'WEBP',quality=85)
    else: im.save(b,'PNG',optimize=True)
    ASSETS[name]='data:image/'+('webp' if photo else 'png')+';base64,'+base64.b64encode(b.getvalue()).decode()
scene=Path('C:/ADHD_agent/KB/产出-本地化与美术/X3/钓鱼_阿米娜钓鱼大师_20261106/落地进游戏_20261110/主界面场景_20261110/06_落库')
poster=scene/'AminaSternPosterV7.jpg'
assert poster.exists(),poster
add('scene',Image.open(poster).resize((720,1280)),True)
for name,im in m.C.items(): add(name,im)
add('world',v.rank_entry('世界排名',v.FRAME_RAINBOW,v.ICON_CLUB))
add('daily',v.rank_entry('每日排名',v.FRAME_GOLD,v.ICON_WHALE))
add('wood',v.v25.wood((108,466),vertical=True))
add('cast',v.v22.cast_btn('开始钓鱼',1))
add('bait',v.v22.ICON_BAIT)
add('shell',v.v22.ICON_SHELL)
add('gift',v.v23.round_btn((576,377),badge=(613,344)))
add('rod',v.v23.round_btn((671,377)))
for name,path in {
 'button':'Assets/Res/UI/Spirits/CommonNew/img_bm_anniu_jianding_2.png',
 'multi':'Assets/Res/UI/Spirits/FishingMultiBtn20261110/img_fishing_multi_btn.png',
}.items():
    p=Path('C:/x3-project/client')/path
    if p.exists(): add(name,Image.open(p))
fish=[]
for row in Path('E:/X3FishingIncr_20261110/atlas_icons.tsv').read_text(encoding='utf-8-sig').strip().splitlines():
    r=row.split('\t')
    if not r[0].startswith('item'):
        fish.append({'id':r[0],'quality':int(r[1]),'name':r[2]})
        add('fish'+r[0],Image.open(Path('C:/x3-project/client')/r[4]))
(ROOT/'fish.json').write_text(json.dumps(fish,ensure_ascii=False),encoding='utf-8')
for name,path in {'pig':'钓鱼猪/img_fishing_piggy_pig.png','pigbase':'img_fishing_piggy_base.png'}.items():
    p=scene.parent.parent/'存钱罐底座_20261111'/path
    if p.exists(): add(name,Image.open(p))
for name in ['01_进入待机','04_咬钩','05_收线','06_出鱼']:
    p=REF/'运镜分镜'/(name+'.png')
    if p.exists(): add(name,Image.open(p).resize((720,1280)),True)
add('approved',Image.open(REF/'v2.6_20261110/out/v26_01_主界面待机_无批注.png'),True)
add('atlasReference',Image.open(REF/'图鉴_20261111/out/atlas_01_图鉴页_无批注.png'),True)
(ROOT/'assets.json').write_text(json.dumps(ASSETS,ensure_ascii=False),encoding='utf-8')
from bs4 import BeautifulSoup
doc=BeautifulSoup((ROOT/'reference.html').read_text(encoding='utf-8'),'html.parser')
scripts='\n'.join(s.get_text() for s in doc.find_all('script'))
scripts=re.sub(r'data:[^\s\"\']+', '[INLINE_ASSET]',scripts)
(ROOT/'reference-structure.txt').write_text(scripts,encoding='utf-8')
print('ASSETS',len(ASSETS),sum(map(len,ASSETS.values())))
print('REFERENCE structure extracted; no auth code copied into prototype.')
