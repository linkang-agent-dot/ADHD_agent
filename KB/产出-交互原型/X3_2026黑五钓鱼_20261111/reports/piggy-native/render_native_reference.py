from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,re
R=Path(__file__).parent;nodes=json.loads((R/'prefab-nodes.json').read_text(encoding='utf-8'));mapping=json.loads((R/'guid-map.json').read_text(encoding='utf-8'));N={n['path'].replace('UiFishingPiggyBank/',''):n for n in nodes};font='C:/x3-project/client/Assets/Res/UI/Font/P2Burbank.ttf'
def sprite(path):
 n=N[path];c=next(c for c in n['components']if c.get('m_Sprite',{}).get('guid'));p=Path(mapping[c['m_Sprite']['guid']]);return Image.open(p).convert('RGBA'),c,p
def sliced(im,size,border):
 w,h=size;l,b,r,t=border;sw,sh=im.size;l=min(l,w//2);r=min(r,w//2);t=min(t,h//2);b=min(b,h//2);out=Image.new('RGBA',size)
 sx=[0,border[0],sw-border[2],sw];sy=[0,border[3],sh-border[1],sh];dx=[0,l,w-r,w];dy=[0,t,h-b,h]
 for i in range(3):
  for j in range(3):
   if sx[i+1]>sx[i] and sy[j+1]>sy[j] and dx[i+1]>dx[i] and dy[j+1]>dy[j]:out.alpha_composite(im.crop((sx[i],sy[j],sx[i+1],sy[j+1])).resize((dx[i+1]-dx[i],dy[j+1]-dy[j]),Image.Resampling.LANCZOS),(dx[i],dy[j]))
 return out
def box(path):
 n=N[path];r=n['rect'];p=path.rsplit('/',1)[0] if '/' in path else '';cx,cy=540,960
 # All rendered bindings here have centered anchors; Bg adds y=-15.
 seg=path.split('/');cur=''
 for part in seg:
  cur=part if not cur else cur+'/'+part
  if cur in N:
   pos=N[cur]['rect'].get('m_AnchoredPosition',{'x':0,'y':0});cx+=pos['x'];cy-=pos['y']
 size=r['m_SizeDelta'];return cx-size['x']/2,cy-size['y']/2,size['x'],size['y']
def art(out,path,force=None):
 im,c,p=sprite(path);x,y,w,h=box(path);w,h=round(w),round(h)
 if c.get('m_Type')==1:
  m=re.search(r'spriteBorder: \{x: (\d+), y: (\d+), z: (\d+), w: (\d+)\}',Path(str(p)+'.meta').read_text(encoding='utf-8'));im=sliced(im,(w,h),list(map(int,m.groups()))) if m else im.resize((w,h))
 elif c.get('m_PreserveAspect'):
  im.thumbnail((w,h),Image.Resampling.LANCZOS);x+=(w-im.width)/2;y+=(h-im.height)/2
 else:im=im.resize((w,h),Image.Resampling.LANCZOS)
 out.alpha_composite(im,(round(x),round(y)))
def text(out,xy,s,size,color,stroke=0,stroke_fill=(43,26,14)):
 ImageDraw.Draw(out).text(xy,s,font=ImageFont.truetype(font,size),fill=color,stroke_width=stroke,stroke_fill=stroke_fill,anchor='mm')
def render(progress=29,target=60,full=False,approved_a=False,purchased=False,price='$2.99'):
 out=Image.new('RGBA',(1080,1920));art(out,'content/Layout');art(out,'content/Layout/NativePopupTitle');text(out,(540,410),'鱼饵存钱罐',45,(248,229,151),2)
 text(out,(540,585),'存钱罐存满了，快去砸开吧！' if full else '每钓到任意一条鱼即可储存',36,(77,43,22))
 if approved_a:
  root=Path('C:/ADHD_agent/KB/产出-本地化与美术/X3/钓鱼_阿米娜钓鱼大师_20261106/落地进游戏_20261110/存钱罐底座_20261111');base=Image.open(root/'img_fishing_piggy_base.png').convert('RGBA');pig=Image.open(root/'钓鱼猪/img_fishing_piggy_pig.png').convert('RGBA');base.thumbnail((500,590),Image.Resampling.LANCZOS);pig.thumbnail((288,270),Image.Resampling.LANCZOS);x,y,w,h=box('content/Layout/Bg/B2Jar');bx=round(x+(w-base.width)/2);by=round(y+(h-base.height)/2);out.alpha_composite(base,(bx,by));out.alpha_composite(pig,(round(x+(w-pig.width)/2),by+189))
 else:art(out,'content/Layout/Bg/B2Jar')
 art(out,'content/Layout/Bg/Content/Use/Cont1/Slider/BackGround');x,y,w,h=box('content/Layout/Bg/Content/Use/Cont1/Slider/BackGround');bar=Image.open(mapping['303889cebb3d5e945abd407e70ca204c']).convert('RGBA');bar=bar.resize((max(1,round((w-30)*min(progress/target,1))),round(h-26)));out.alpha_composite(bar,(round(x+15),round(y+13)));text(out,(540,1325),f'{progress}/{target}',45,(255,243,213),2)
 if not purchased:
  art(out,'content/Layout/Bg/Content/ButtonGroup/BtnGold');text(out,(576,1450),price,48,(255,255,255),2);art(out,'content/Layout/Bg/Content/ButtonGroup/BtnGold/Layout/icon')
 art(out,'content/Layout/Bg/BtnClose');return out.resize((720,1280),Image.Resampling.LANCZOS)
if __name__=='__main__':
 render().save(R/'native-prefab-panel.png');print('Native prefab reference rendered from measured rects and frozen-matching sprites; NOT Unity screenshot')
