from pathlib import Path
import json,sys,base64,io,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).parent;P=R.parents[1];CLIENT=Path('C:/x3-project/client');REV=P/'revision-v2';FONT=CLIENT/'Assets/Res/UI/Font/P2Burbank.ttf'
feedback=Path('D:/KB_录屏过程稿/产出-交互原型/X3_2026黑五钓鱼_20261111/用户反馈_20261112/传奇收获界面_用户说奇怪.png')
idle=Path('C:/ADHD_agent/KB/产出-本地化与美术/X3/钓鱼_阿米娜钓鱼大师_20261106/落地进游戏_20261110/主界面场景_20261110/06_落库/AminaSternIdleV7.mp4')
A=json.loads((REV/'native-assets.json').read_text(encoding='utf-8'));F=json.loads((REV/'native-fish.json').read_text(encoding='utf-8'));batch=[f['id'] for f in F[24:]]+[F[0]['id'],F[1]['id']];assert len(batch)==10
W,H=850,1198
cap=cv2.VideoCapture(str(idle));ok,raw=cap.read();cap.release();assert ok
source=cv2.resize(raw,(720,1280));target=cv2.imdecode(np.fromfile(str(feedback),np.uint8),cv2.IMREAD_COLOR)
sift=cv2.SIFT_create(nfeatures=3500);k1,d1=sift.detectAndCompute(cv2.cvtColor(source,cv2.COLOR_BGR2GRAY),None);k2,d2=sift.detectAndCompute(cv2.cvtColor(target,cv2.COLOR_BGR2GRAY),None)
pairs=cv2.BFMatcher().knnMatch(d1,d2,k=2);matches=[m for m,n in pairs if m.distance<.7*n.distance];x=np.float32([k1[m.queryIdx].pt for m in matches]);y=np.float32([k2[m.trainIdx].pt for m in matches]);M,inliers=cv2.estimateAffinePartial2D(x,y,method=cv2.RANSAC,ransacReprojThreshold=3);assert int(inliers.sum())>100
Image.fromarray(cv2.cvtColor(raw,cv2.COLOR_BGR2RGB)).save(R/'source-world.png')
warped=cv2.warpAffine(source,M,(W,H));g0=cv2.cvtColor(warped,cv2.COLOR_BGR2GRAY).astype(float);g1=cv2.cvtColor(target,cv2.COLOR_BGR2GRAY).astype(float);yy,xx=np.indices((H,W));mask=(((xx<230)&(yy<850))|((xx>770)&(yy<730)))&(g0>50);ratio=float(np.median(g1[mask]/g0[mask]))
def font(size):return ImageFont.truetype(str(FONT),round(size))
def text(im,xy,s,size,fill=(255,237,199),stroke=(57,31,11),sw=2,anchor='mm'):
 ImageDraw.Draw(im).text(xy,s,font=font(size),fill=fill,stroke_width=sw,stroke_fill=stroke,anchor=anchor)
def rgba(path):return Image.open(path).convert('RGBA')
def asset(k):return Image.open(io.BytesIO(base64.b64decode(A[k].split(',')[1]))).convert('RGBA')
def fit(im,size):
 im=im.copy();im.thumbnail(size,Image.Resampling.LANCZOS);return im
def nine(src,size,l=70,t=50,r=70,b=50):
 w,h=size;sw,sh=src.size;out=Image.new('RGBA',size)
 for a,c,u,v in [(0,l,0,l),(l,sw-r,l,w-r),(sw-r,sw,w-r,w)]:
  for d,e,g,k in [(0,t,0,t),(t,sh-b,t,h-b),(sh-b,sh,h-b,h)]:out.alpha_composite(src.crop((a,d,c,e)).resize((v-u,k-g),Image.Resampling.LANCZOS),(u,g))
 return out
frame_gold=rgba(CLIENT/'Assets/Res/UI/Spirits/CommonNew/img_cm_bg_iconkuang_gold.png');frame_purple=rgba(CLIENT/'Assets/Res/UI/Spirits/CommonNew/img_cm_bg_Purple.png')
coin=rgba(CLIENT/'Assets/Res/UI/Sprite/FishingGame/151104017.png');bait=rgba(CLIENT/'Assets/Res/UI/Sprite/FishingGame/FishingBait.png');tray=asset('wood').transpose(Image.Transpose.ROTATE_90);cardframe=rgba(REV/'reward-extract/reward_empty_frame_final.png')
def item_unit(icon,number,size,frame=frame_gold,padding=.84):
 out=frame.resize((size,size),Image.Resampling.LANCZOS);ic=fit(icon,(round(size*padding),round(size*padding)));out.alpha_composite(ic,((size-ic.width)//2,(size-ic.height)//2-2));text(out,(size-5,size-6),str(number),size*.29,fill='white',stroke=(20,20,30),sw=max(1,round(size/40)),anchor='rs');return out

def ui(first=False):
 im=Image.new('RGBA',(W,H));text(im,(425,61),'传奇收获',52,fill=(255,224,153),stroke=(90,44,10),sw=3)
 card=cardframe.resize((320,409),Image.Resampling.LANCZOS);fish=fit(asset('fish217700034'),(222,234));card.alpha_composite(fish,((320-fish.width)//2,74+(234-fish.height)//2));text(card,(160,352),'大王乌贼',29,fill=(82,46,18),stroke=(250,231,179),sw=1)
 if first:text(card,(60,43),'NEW!',39,fill=(255,116,46),stroke=(255,248,217),sw=3)
 card=card.rotate(5,Image.Resampling.BICUBIC,expand=True);pos=(425-card.width//2,332-card.height//2);shadow=Image.new('RGBA',card.size,(0,0,0,0));shadow.putalpha(card.getchannel('A').point(lambda a:round(a*.6)));shadow=shadow.filter(ImageFilter.GaussianBlur(10));im.alpha_composite(shadow,(pos[0],pos[1]+8));im.alpha_composite(card,pos)
 for x,icon,count,frame,label in [(291,coin,328,frame_gold,'鱼币'),(455,bait,3,frame_purple,'目标达成奖励')]:
  im.alpha_composite(item_unit(icon,count,104,frame,padding=.76 if icon is coin else .84),(x,565));text(im,(x+52,692),label,20,sw=1)
 panel=nine(tray,(654,190),l=16,t=16,r=16,b=16);text(panel,(327,22),'本次收获 · 10条',24,fill=(255,238,204),stroke=(68,33,12),sw=2)
 for i,id in enumerate(batch):panel.alpha_composite(item_unit(asset('fish'+id),1,68),(61+(i%5)*116,38+(i//5)*72))
 im.alpha_composite(panel,(98,710));text(im,(425,923),'轻触继续钓鱼',21,fill=(232,226,210),stroke=(17,19,24),sw=1);im.save(R/('ui-new.png' if first else 'ui-normal.png'))
ui();ui(True)
def data(path):return 'data:image/png;base64,'+base64.b64encode(Path(path).read_bytes()).decode()
world=data(R/'source-world.png');before=data(feedback);normal=data(R/'ui-normal.png');new=data(R/'ui-new.png');basket='C:/x3-project/client/Assets/Res/UI/Spirits/FishingX3Refresh20261019/icons/empty-basket.png';a,c,e=M[0];b,d,f=M[1];matrix=f'matrix({a},{b},{c},{d},{e},{f})'
html='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>传奇结算 · 静态评审</title><style>body{margin:0;padding:24px;background:#101b29;color:#edf1f5;font:20px "Microsoft YaHei",sans-serif}h1{font-size:28px;margin:0 0 8px}p{margin:8px 0 20px;color:#b4c3d2}button{font:inherit;color:white;background:#30566c;border:0;padding:9px 15px;margin-right:8px;cursor:pointer}#pair{display:flex;gap:20px;width:1720px;margin-top:20px}.label{height:44px;line-height:44px;font-weight:bold}.scene{position:relative;width:850px;height:1198px;overflow:hidden;background:#10131b}.before{width:850px;height:1198px;display:block}.world{position:absolute;width:720px;height:1280px;transform-origin:0 0}.world>.bg{position:absolute;width:720px;height:1280px}.basket{position:absolute;left:383px;top:838.921875px;width:182px;height:169px;object-fit:contain}.shadow{position:absolute;left:411px;top:993px;width:126px;height:15px;border-radius:50%;background:#160d09;opacity:.36;filter:blur(3px)}.shade{position:absolute;inset:0;background:rgba(0,0,0,.6)}.ui{position:absolute;inset:0;width:850px;height:1198px}</style><h1>传奇收获 · 静态效果评审</h1><p>只评静态层级与信息组织。主网页和钓鱼流程尚未修改。左侧保留用户原截图；右侧以同一背景视角对齐。</p><button id="normal">常规传奇（同截图状态）</button><button id="first">首次发现（NEW!条件示例）</button><div id="pair"><div><div class="label">现状 · 用户截图</div><img class="before" src="__BEFORE__"></div><div><div class="label" id="stateLabel">静态提案 · 常规传奇</div><div class="scene" id="after"><div class="world" style="transform:__MATRIX__"><img class="bg" src="__WORLD__"><div class="shadow"></div><img class="basket" src="__BASKET__"></div><div class="shade"></div><img class="ui" id="ui" src="__NORMAL__"></div></div></div><script>const normal='__NORMAL__',first='__NEW__';function show(n){document.querySelector('#ui').src=n?first:normal;document.querySelector('#stateLabel').textContent=n?'静态提案 · 首次发现示例':'静态提案 · 常规传奇'}document.querySelector('#normal').onclick=()=>show(false);document.querySelector('#first').onclick=()=>show(true);if(new URLSearchParams(location.search).has('new'))show(true)</script></html>'''
for k,v in [('BEFORE',before),('MATRIX',matrix),('WORLD',world),('BASKET',data(basket)),('NORMAL',normal),('NEW',new)]:html=html.replace('__'+k+'__',v)
(R/'preview.html').write_text(html,encoding='utf-8');ground=(M@np.array([474,1000,1])).tolist();alpha_top=(M@np.array([474,846.84375,1])).tolist()
proposal={'scope':'STATIC REVIEW ONLY. No runtime integration, no source/c6 video edits.','canvas':[850,1198],'sample':{'quality':4,'spotlight':'217700034','coins':328,'target_bait':3,'batch':batch,'main_new_flag':False,'new_variant_only':True},'world':{'registration':M.tolist(),'matches':len(matches),'inliers':int(inliers.sum()),'basket_canvas_anchor':[474,1000],'basket_projected_anchor':ground,'basket_projected_alpha_top':alpha_top,'shade_alpha':.6,'original_unoccluded_brightness_ratio_median':ratio},'layout':{'card_center':[425,332],'card_angle_deg':-5,'card_source_full_size':[320,409],'reward_units':[[291,565,104,104],[455,565,104,104]],'batch_tray':[98,710,654,190],'batch_grid':[5,2],'batch_cell':68,'continue_hint_center':[425,923]},'binding_findings':{'old_shade_alpha':.6,'old_batch_is':'actual result.batch, not goal progress','old_basket_anchor_correct':True,'new_marker':'only if spotlight appears in result.newIds','close_proposal':'after approval: card shrinks toward fixed basket mouth, no additional rewards'},'sources':{'native_font':str(FONT),'reward_card':str(REV/'reward-extract/reward_empty_frame_final.png'),'unit_frame_gold':str(CLIENT/'Assets/Res/UI/Spirits/CommonNew/img_cm_bg_iconkuang_gold.png'),'unit_frame_bait':str(CLIENT/'Assets/Res/UI/Spirits/CommonNew/img_cm_bg_Purple.png'),'tray':'native-assets.json existing complete wood panel; rotated90,9slice16px','basket':basket,'fish_icons':'native-assets A.fish; same atlas_icons.tsv DKIcon source'}}
(R/'proposal.json').write_text(json.dumps(proposal,ensure_ascii=False,indent=2),encoding='utf-8');print('BUILT STATIC',R/'preview.html');print('background unoccluded ratio',ratio,'basket ground',ground)
