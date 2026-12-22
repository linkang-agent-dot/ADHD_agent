"""Render native UI modules using the already-approved effect builders, never CSS replacements."""
from pathlib import Path
import sys,io,json,base64,re,inspect
from PIL import Image,ImageDraw
sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).parent;P=R.parent
REF=Path('C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/钓鱼优化_效果图_20261105')
sys.path.insert(0,str(REF/'v2.6_20261110'))
import build_v26 as v
m=v.m;v21=v.v21;v22=v.v22;v23=v.v23
sys.path.insert(0,str(REF/'图鉴_20261111'))
import build_atlas as atlas
sys.path.insert(0,str(REF))
import build_layout_mockups as layout
A=json.loads((P/'assets.json').read_text(encoding='utf-8'))
def add(k,im,photo=False):
 b=io.BytesIO()
 im.save(b,'WEBP',quality=88 if photo else 94,method=4)
 A[k]='data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
 (R/'asset-previews').mkdir(exist_ok=True)
 if k in ['native_main','native_rod0','native_book','native_reel','scene_reel']:
  im.save(R/'asset-previews'/(k+'.png'))
m.tag_mock=lambda *a,**kw:None
orig_otext=m.otext
def quiet_text(im,xy,text,*args,**kw):
 if im.size==(108,466) and xy[1] in [62,106]:return
 if text=='待定':return
 text={'自动钓鱼':'跳过动画','逐条连续钓':'单次直接结算','阿米娜（占位）':'阿米娜','（皮肤占位）':'专属英雄皮肤',
 '自动钓鱼：逐条连续钓、跳过动画。一键全购三档全拿！':'最高档解锁跳过动画。一键全购三档全拿！'}.get(text,text)
 orig_otext(im,xy,text,*args,**kw)
m.otext=quiet_text

# Preserve every approved stage as a complete scene frame. No character scaling or crops added.
for k,name in {'idle':'01_进入待机','cast':'02_抛竿','wait':'03_等待','bite':'04_咬钩','reel':'05_收线','catch':'06_出鱼','basket':'07_鱼飞入鱼篓','reward':'08_弹奖励','stormbite':'09_高级档_咬钩','stormreel':'10_高级档_收线'}.items():
 add('scene_'+k,m.storyboard(name+'.png'),True)

# Main chrome is rendered by the original v2.6 builder as ONE complete image module.
# Resource/level scalar bindings are intentionally blank; all artwork and labels stay native.
v.tab_bar_no_rank=lambda im:None
main=Image.new('RGBA',(720,1280))
v.chrome(main,hit=(False,False,False),coin='',bait='')
add('native_main',main)
hud=Image.new('RGBA',(720,1280));m.title_bar(hud,coin='',bait='');add('native_hud',hud)

# Footer states use the original native tab modules and original text renderer.
puzzle=Path('C:/x3-project/client/Assets/Res/UI/Spirits/ActvVoyage/img_Activity_anniv_voyage_puzzle_icon.png')
for selected in range(5):
 im=Image.new('RGBA',(720,134))
 im.alpha_composite(m.C['tabbar'].crop((0,120,720,134)).resize((720,134)))
 im.alpha_composite(m.C['tab_back'],(0,34))
 for i,(label,key) in enumerate([('钓鱼大师','tab_fish'),('鱼币兑换','tab_ex'),('钓鱼战令','tab_bp'),('每日补给','tab_supply'),('钓鱼拼图',None)]):
  t=(m.C[key] if key else m.C['tab_bp']).copy()
  if key is None:
   t=m.blank_tab(t);m.cover(t,(14,6,98,84),src_box=(4,2,12,10),src=t)
   icon=Image.open(puzzle).convert('RGBA');icon.thumbnail((80,75));t.alpha_composite(icon,((112-icon.width)//2,5))
   orig_otext(t,(56,100),label,22,fill=(255,245,225),stroke=(40,20,6),sw=2)
  # Existing selected tab is a complete module. Preserve art; selection uses native gold edge.
  if i==selected:
   ImageDraw.Draw(t).rounded_rectangle((1,0,t.width-2,t.height-2),radius=8,outline=(255,226,135),width=3)
  im.alpha_composite(t.resize((108,118),Image.Resampling.LANCZOS),(122+i*116,2))
 add('native_tabs'+str(selected),im)
for n in [1,5,10]:
 add('native_cast'+str(n),v22.cast_btn('开始钓鱼',n));add('native_multi'+str(n),v21.multi_btn('X'+str(n),54))
add('native_skip0',v21.auto_btn(False,60));add('native_skip1',v21.auto_btn(True,60))
add('native_shell',v22.shell_btn())
add('native_reel',layout.C['reel'])
add('native_ripple',layout.RING)
for mask in range(8):add('native_target'+str(mask),v.v25.target_column(tuple(bool(mask&(1<<i)) for i in range(3))))

# Entire three-column pack page; generate native ownership states, not HTML cards.
captured={}
def capture(im,name,*args,**kw):captured[name]=im.copy()
old_save=m.save;m.save=capture
old_badge=m.badge;m.badge=lambda im,center,r,text:old_badge(im,center,r,'权益')
m.s02_rodpack();rod=captured['v2_02_鱼竿购买_组合礼包']
for state in range(4):
 im=rod.copy()
 for i,box in enumerate([(42,1024,232,1088),(264,1024,455,1088),(488,1024,684,1088)]):
  if state>=i+1:
   # Native disabled purchase button: tint only its own full module, then original font.
   btn=im.crop(box).convert('L').convert('RGBA');im.alpha_composite(btn,(box[0],box[1]))
   orig_otext(im,((box[0]+box[2])//2,1055),'已解锁',27,fill=(255,245,220),stroke=(70,50,30),sw=2)
 if state:
  box=(158,1152,588,1238);btn=im.crop(box).convert('L').convert('RGBA');im.alpha_composite(btn,(box[0],box[1]))
 add('native_rod'+str(state),im,True)
m.badge=old_badge;m.save=old_save

# Book base remains the original complete native book. Left and right are full data modules.
left_source=inspect.getsource(atlas.left_page).replace('if k == 0:', 'if False:')
exec(left_source,atlas.__dict__)
select_frame=Image.new('RGBA',(180,174))
ImageDraw.Draw(select_frame).rounded_rectangle((1,1,177,169),10,outline=(255,214,90,255),width=5)
add('book_selection',select_frame)
book=atlas.SHOT.copy()
atlas.left_page(book,0)
# Original generated book exact parent rectangles, not screenshot-coordinate guessing.
m.cover(book,(72,440,520,1665),color=atlas.PAGE)
m.cover(book,(570,440,1005,1700),color=atlas.PAGE)
alpha=Image.new('L',book.size);ImageDraw.Draw(alpha).rectangle((40,320,1040,1800),fill=255);book.putalpha(alpha)
add('native_book',book.resize((720,1280)),True)
for page in range(4):
 for count in range(33):
  im=atlas.SHOT.copy();m.cover(im,(72,440,520,1665),color=atlas.PAGE)
  saved=atlas.FISH
  atlas.FISH=saved[page*8:page*8+8]
  atlas.left_page(im,max(0,min(8,count-page*8)))
  atlas.FISH=saved
  m.cover(im,(200,1450,400,1500),color=atlas.PAGE)
  orig_otext(im,(295,1474),f'{count}/32',34,fill=atlas.INK,stroke=(255,245,225),sw=0)
  m.cover(im,(80,1505,510,1665),color=atlas.PAGE)
  # Node strip remains original; horizontal pages expose its later native nodes.
  strip=atlas.milestone_strip(count);offset=min(page*220,max(0,strip.width-425))
  im.alpha_composite(strip.crop((offset,0,offset+425,150)),(82,1512))
  add(f'book_left_{page}_{count}',im.crop((72,440,520,1665)).resize((299,817)),True)
for i,row in enumerate(atlas.FISH):
 im=atlas.SHOT.copy();atlas.right_page(im,row,True)
 add('book_right_'+str(i),im.crop((570,440,1005,1700)).resize((290,840)),True)
 m.cover(im,(892,462,1004,570),color=atlas.PAGE)
 add('book_right_claimed_'+str(i),im.crop((570,440,1005,1700)).resize((290,840)),True)

# Existing complete popup/template modules for secondary screens.
RUNTIME=Path('C:/x3-project/AIDocs/fishing-game/resource-cleanup-20261020/runtime/screenshots')
for key,fn in {'native_basket':'06-basket-112426129176.png','native_select':'09-order-select-112431519796.png','native_daily':'11-daily-rank-112437837890.png','native_piggy':'18-piggy-112444469603.png','native_guide':'05-guide-112420711432.png'}.items():
 add(key,Image.open(RUNTIME/fn).convert('RGB').resize((720,1280)),True)

# Native original art files used only on pages whose complete confirmed states do not exist.
for path in Path('C:/x3-project/client/Assets/Res/UI/Spirits/FishingFeedback20261015Batch2').rglob('*.png'):
 if path.parent.name in ['common','daily','results','records','piggy']:
  add(path.stem,Image.open(path).convert('RGBA'))
for k,path in {
 'native_button':'C:/x3-project/client/Assets/Res/UI/Spirits/CommonNew/img_bm_anniu_jianding_2.png',
 'native_itemframe':'C:/x3-project/client/Assets/Res/UI/Spirits/CommonNew/img_cm_bg_iconkuang_gold.png',
 'puzzle_art':str(puzzle)
}.items():
 p=Path(path)
 if p.exists():add(k,Image.open(p).convert('RGBA'))
# Render a tilted reward-card asset from native result art, keeping all art inside one image.
card=Image.new('RGBA',(440,590),(249,231,190,255));d=ImageDraw.Draw(card)
d.rectangle((8,8,431,581),outline=(146,103,49),width=5)
bg=Image.new('RGBA',(404,374),(42,75,98,255));card.alpha_composite(bg,(18,18))
fish=Image.open(io.BytesIO(base64.b64decode(A['fish217700064'].split(',')[1]))).convert('RGBA');fish.thumbnail((340,310));card.alpha_composite(fish,((440-fish.width)//2,52))
orig_otext(card,(220,422),'首次发现',38,fill=(255,239,138),stroke=(78,37,12),sw=3)
orig_otext(card,(220,474),'珍珠贝',38,fill=(79,48,24),stroke=(250,236,207),sw=1)
orig_otext(card,(220,536),'轻触继续钓鱼',25,fill=(109,81,51),stroke=(250,236,207),sw=0)
add('native_reward_card',card)

(R/'native-assets.json').write_text(json.dumps(A,ensure_ascii=False),encoding='utf-8')
print('Native assets',len(A),'encoded bytes',sum(len(x) for x in A.values()),flush=True)
