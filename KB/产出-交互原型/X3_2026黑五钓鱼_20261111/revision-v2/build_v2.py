from pathlib import Path
import json,sys,io,base64,re
from PIL import Image,ImageFont,ImageDraw
sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).parent;P=R.parent
A=json.loads((R/'native-assets.json').read_text(encoding='utf-8'))
if (R/'book-state-assets.json').exists():A.update(json.loads((R/'book-state-assets.json').read_text(encoding='utf-8')))
if (R/'target-assets.json').exists():A.update(json.loads((R/'target-assets.json').read_text(encoding='utf-8')))
def asset(k,p):
 im=Image.open(p).convert('RGBA')
 # The reel is rendered at 390x208: retain 2x density instead of uploading a
 # 2039x1135 texture on its first visible frame. Source artwork stays untouched.
 if k=='native_reel':im.thumbnail((780,416),Image.Resampling.LANCZOS)
 buf=io.BytesIO();im.save(buf,'WEBP',quality=94)
 A[k]='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()
if (R/'reward-assets.json').exists():
 for key,path in json.loads((R/'reward-assets.json').read_text(encoding='utf-8')).items():asset(key,path)
asset('native_book_entry','C:/x3-project/client/Assets/Res/UI/Spirits/FishingControlDeck20261015/img_fishing_deck_book.png')
asset('native_deck_basket','C:/x3-project/client/Assets/Res/UI/Spirits/FishingX3Refresh20261019/icons/empty-basket.png')
asset('coinicon','C:/x3-project/client/Assets/Res/UI/Sprite/FishingGame/151104017.png')
# Piggy entry/display use full approved A sprites and existing native entry backing.
# Keep each assembled visual atomic; no generated icon, crops or DOM repaint.
piggy_root=Path('C:/ADHD_agent/KB/产出-本地化与美术/X3/钓鱼_阿米娜钓鱼大师_20261106/落地进游戏_20261110/存钱罐底座_20261111')
pig=Image.open(piggy_root/'钓鱼猪/img_fishing_piggy_pig.png').convert('RGBA')
base=Image.open(piggy_root/'img_fishing_piggy_base.png').convert('RGBA')
back=Image.open('C:/x3-project/client/Assets/Res/UI/Spirits/FishingControlDeck20261015/img_fishing_deck_entry.png').convert('RGBA')
def fit_full(im,box):
 copy=im.copy();copy.thumbnail(box,Image.Resampling.LANCZOS);return copy
def store_module(key,im):
 buf=io.BytesIO();im.save(buf,'WEBP',lossless=True);A[key]='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()
entry=Image.new('RGBA',(224,252))
entry.alpha_composite(fit_full(back,(212,226)),(6,0))
small=fit_full(pig,(154,146));entry.alpha_composite(small,((224-small.width)//2,28))
ImageDraw.Draw(entry).text((112,190),'存钱罐',font=ImageFont.truetype('C:/x3-project/client/Assets/Res/UI/Font/P2Burbank.ttf',34),fill=(255,245,225),stroke_width=2,stroke_fill=(40,20,6),anchor='mm')
store_module('native_piggy_entry',entry)
hero=Image.new('RGBA',(1044,500))
stand=fit_full(base,(496,500));hero.alpha_composite(stand,((1044-stand.width)//2,0))
figure=fit_full(pig,(288,270));hero.alpha_composite(figure,((1044-figure.width)//2,189))
store_module('native_piggy_display',hero)
# Restore the approved shell button's caption as part of its atomic image module.
# The dark circular background is intentional in the approved v2.2 source.
for n in range(21):
 key='native_shell'+str(n);button=Image.open(io.BytesIO(base64.b64decode(A[key].split(',')[1]))).convert('RGBA')
 module=Image.new('RGBA',(105,125));module.alpha_composite(button)
 ImageDraw.Draw(module).text((45,110),'选鱼',font=ImageFont.truetype('C:/x3-project/client/Assets/Res/UI/Font/P2Burbank.ttf',18),fill=(255,245,225),stroke_width=1,stroke_fill=(40,20,6),anchor='mm')
 buf=io.BytesIO();module.save(buf,'WEBP',quality=94);A[key]='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()
for key,name in [('head_exchange','fishing_exchange_head_v1.png'),('head_pass','fishing_battlepass_head_v1.png'),('head_supply','fishing_daily_supply_head_v1.png')]:
 asset(key,'C:/x3-project/client/Assets/Res/UI/Sprite/FishingGame/Head20261102/'+name)
asset('card180112','E:/X3FishingIncr_20261110/atlas_assets/card_180112.png')
token=next(l.split('\t') for l in Path('E:/X3FishingIncr_20261110/atlas_icons.tsv').read_text(encoding='utf-8-sig').splitlines() if l.startswith('item52003\t'))
asset('token52003',Path('C:/x3-project/client')/token[4])
F=json.loads(((R/'native-fish.json') if (R/'native-fish.json').exists() else (P/'fish.json')).read_text(encoding='utf-8'))
from reward_modules import add_reward_modules
add_reward_modules(A,F)
from x3_view_modules import add_x3_modules
X3CFG=add_x3_modules(A,F)
from quality_modules import load_palette
QUALITY_PALETTE=load_palette()
# Keep all live UI state families, but do not ship abandoned v1 screenshots,
# the superseded book_left series, or unused raw component exports.
source=''.join((R/n).read_text(encoding='utf-8') for n in ['fish_quality.js','reward.js','native.js','x3_views.js','app_v2.html'])
keep=set(re.findall(r"img\('([^']+)'",source))|set(re.findall(r'A\.([A-Za-z_][A-Za-z_0-9]*)',source))
# Asset IDs also occur in data-driven page dictionaries/tuples (e.g. headers).
# Retain every matching literal, not just direct img()/A.member call sites.
keep.update(set(re.findall(r'''['"]([A-Za-z_][A-Za-z_0-9]*)['"]''',source))&set(A))
keep.update(['native_button','img_fishing_b2_common_panel','img_fishing_b2_common_row','img_fishing_b2_common_card','card180112','token52003','shell','bait','gift','puzzle_art'])
keep.update('fish'+f['id'] for f in F)
family=r'(x3_.*|harvest_.*|scene_.*|native_(rod|tabs|cast|multi|skip|shell)\d*|book_(shell|cell|right|selection).*|target_\d+_\d+)'
keep.update(k for k in A if re.fullmatch(family,k))
removed={k:len(v) for k,v in A.items() if k not in keep};A={k:v for k,v in A.items() if k in keep}
print('Unused assets omitted:',len(removed),'; encoded bytes saved:',sum(removed.values()))
from fontTools.ttLib import TTFont
motion={'idle':{'path':'C:/ADHD_agent/KB/产出-本地化与美术/X3/钓鱼_阿米娜钓鱼大师_20261106/落地进游戏_20261110/主界面场景_20261110/06_落库/AminaSternIdleV7.mp4','approval':'用户已确认V7待机'}}
# Only explicitly reviewed replacements may be added; rejected V7b is excluded.
if (R/'motion-approved.json').exists():motion.update(json.loads((R/'motion-approved.json').read_text(encoding='utf-8')))
slots=json.loads((R/'motion-slots.json').read_text(encoding='utf-8'))
if not slots['lift']['enabled']:motion.pop('lift',None)
elif 'lift' not in motion:raise ValueError('Enabled lift slot needs c6-approved path in motion-approved.json')
if slots['lift']['enabled']:
 handoff=slots['lift']['handoff'];assert handoff['measured'] and isinstance(handoff['fish_center'],list) and len(handoff['fish_center'])==2,'Measure c6 exit fish center before enabling lift'
 assert all(isinstance(v,(int,float)) and 0<=v<=lim for v,lim in zip(handoff['fish_center'],[720,1280])),'Invalid lift handoff coordinates'
M={}
for key,info in motion.items():
 if key=='lift':assert info.get('approval'),'Lift source needs explicit leader approval'
 path=Path(info['path']);assert path.exists(),path
 assert 'V7b' not in path.name,'Rejected V7b clip must not be reconnected'
 M[key]={'data':'data:video/mp4;base64,'+base64.b64encode(path.read_bytes()).decode(),'approval':info['approval']}
from fontTools import subset
font=TTFont('C:/x3-project/client/Assets/Res/UI/Font/P2Burbank.ttf')
chars=''.join((R/n).read_text(encoding='utf-8') for n in ['app_v2.html','native.css','native.js','fish_quality.js','reward.js','x3_views.js','x3_views.css','fish_quality.css'])+json.dumps(F,ensure_ascii=False)+json.dumps(X3CFG,ensure_ascii=False)
sub=subset.Subsetter();sub.populate(text=chars);sub.subset(font);font.flavor='woff';buf=io.BytesIO();font.save(buf)
css='@font-face{font-family:GameFont;src:url(data:font/woff;base64,'+base64.b64encode(buf.getvalue()).decode()+') format("woff");font-display:swap}\n'+(R/'native.css').read_text(encoding='utf-8')
css+='\n'+(R/'x3_views.css').read_text(encoding='utf-8')
css+='\n'+(R/'fish_quality.css').read_text(encoding='utf-8')
css+='\n.nativeButton{background-image:url('+A['native_button']+');background-size:100% 100%;border:0;box-shadow:none;padding:14px 21px}.nativeButton.green{background-image:linear-gradient(#b9e46e,#739f2e,#467b19)}\n'
css+='\n.nativeModal{background:transparent;border-style:solid;border-width:60px 38px 44px;border-image:url('+A['img_fishing_b2_common_panel']+') 150 100 110 100 fill stretch;border-radius:0;padding:16px}.nativeModal h2{background:transparent;color:#65411f;text-shadow:0 1px #fff1c8;margin:-6px 0 20px;padding:0 20px;font-size:34px}.nativeModal .nativeGoldRow,.rankRow{background:url('+A['img_fishing_b2_common_row']+') center/100% 100%;border:0}.rankRow{padding:22px 16px;margin-bottom:10px}.nativeModal .item{background:url('+A['img_fishing_b2_common_card']+') center/100% 100%;border:0;padding:12px 8px}.nativeModal .modalClose{right:0;top:0}\n'
html=(R/'app_v2.html').read_text(encoding='utf-8').replace('__NATIVE_CSS__',css).replace('__NATIVE_JS__','\n'.join((R/n).read_text(encoding='utf-8') for n in ['fish_quality.js','reward.js','native.js','x3_views.js'])).replace('__QUALITY_PALETTE__',json.dumps(QUALITY_PALETTE,ensure_ascii=False)).replace('__ASSETS__',json.dumps(A,ensure_ascii=False)).replace('__FISH__',json.dumps(F,ensure_ascii=False)).replace('__MOTION__',json.dumps(M,ensure_ascii=False)).replace('__MOTION_SLOTS__',json.dumps(slots,ensure_ascii=False)).replace('__X3_CONFIG__',json.dumps(X3CFG,ensure_ascii=False))
assert not any(k in html for k in ['__ASSETS__','__FISH__','__NATIVE_CSS__','__NATIVE_JS__','__MOTION__','__MOTION_SLOTS__','__X3_CONFIG__'])
if '--only-delivery' not in sys.argv:(R/'index-v2.html').write_text(html,encoding='utf-8')
(P/'index.html').write_text(html,encoding='utf-8')
print('v2 built',len(html.encode('utf-8')),'bytes;',len(A),'inline assets')
