"""Constrain generated panel recolor to the original approved asset, then measure."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from collections import deque
import numpy as np,json,hashlib,sys

P=Path(__file__).parent
S=P.parent/'img_heros_card_skin_title_supreme_adina_v2-1.png'
T=P/'img_heros_card_skin_title_supreme_adina_v2-2.png'
src=Image.open(S).convert('RGBA')
a=np.asarray(src).copy()
generated=Image.open(P/'imagegen_dark_panel_raw.png').convert('RGBA').resize(src.size,Image.Resampling.LANCZOS)
b=np.asarray(generated).copy()
# Grow only the connected burgundy interior, bounded by the original gold rim.
rgb=a[:,:,:3].astype(float)
eligible=(rgb[:,:,0]>2.6*np.maximum(rgb[:,:,1],rgb[:,:,2]))&(rgb[:,:,1]<45)&(a[:,:,3]>250)
eligible[:12,:]=False;eligible[60:,:]=False;eligible[:,:38]=False;eligible[:,166:]=False
mask=np.zeros(eligible.shape,dtype=bool)
q=deque([(99,36)])
while q:
    x,y=q.popleft()
    if not(0<=x<198 and 0<=y<72) or mask[y,x] or not eligible[y,x]:continue
    mask[y,x]=True
    q.extend([(x-1,y),(x+1,y),(x,y-1),(x,y+1)])
# Keep the rim untouched; one-pixel feather remains strictly inside the mask.
weight=np.asarray(Image.fromarray((mask*255).astype('uint8')).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.45))).astype(float)/255
weight[~mask]=0
out=a.copy()
out[:,:,:3]=np.rint(a[:,:,:3]*(1-weight[:,:,None])+b[:,:,:3]*weight[:,:,None]).astype('uint8')
out[:,:,3]=a[:,:,3]
Image.fromarray(out).save(T)
Image.fromarray((mask*255).astype('uint8')).save(P/'interior_edit_mask.png')
assert np.array_equal(out[:,:,3],a[:,:,3])
assert np.array_equal(out[~mask],a[~mask])

def luminance(rgb):
    z=np.asarray(rgb,dtype=float)/255
    z=np.where(z<=.04045,z/12.92,((z+.055)/1.055)**2.4)
    return z@np.array([.2126,.7152,.0722])
def ratio(fg,bg):
    x,y=luminance(fg),luminance(bg)
    return (np.maximum(x,y)+.05)/(np.minimum(x,y)+.05)

roi=(71,21,140,52)
fg=np.array([233,89,58])
facts=[]
for name,im in [('v2-1',src),('v2-2',Image.open(T).convert('RGBA'))]:
    r=np.asarray(im)
    patch=r[roi[1]:roi[3],roi[0]:roi[2],:3]
    mean=patch.mean(axis=(0,1))
    slot=np.asarray(im.resize((160,64),Image.Resampling.LANCZOS))
    textbg=slot[19:46,57:113,:3]
    facts.append({'version':name,'roi_native_xyxy':roi,'panel_mean_rgb':mean.tolist(),
      'fixed_text_rgb':fg.tolist(),'contrast_to_mean':float(ratio(fg,mean)),
      'minimum_contrast_in_text_box_fixed_color':float(np.min(ratio(fg,textbg))),
      'minimum_contrast_in_text_box_dark_gradient_color':float(np.min(ratio([214,54,30],textbg)))})
assert facts[1]['contrast_to_mean']>=3
assert facts[1]['minimum_contrast_in_text_box_dark_gradient_color']>=3

font=ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc',21)
glyphfont=ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc',28)
bb=glyphfont.getbbox('至尊')
g=Image.new('L',(bb[2]-bb[0],bb[3]-bb[1]))
ImageDraw.Draw(g).text((-bb[0],-bb[1]),'至尊',font=glyphfont,fill=255)
g=g.resize((56,27),Image.Resampling.LANCZOS)
text=Image.new('RGBA',(56,27))
for y in range(27):
    c=tuple(round(v+(w-v)*y/26) for v,w in zip((255,112,52),(214,54,30)))
    for x in range(56):text.putpixel((x,y),(*c,g.getpixel((x,y))))
items=[('阿迪娜 原版',P.parent/'adina_original.png'),('阿迪娜 v2-1（版式通过 / 对比度未过）',S),('阿迪娜 v2-2（本次交验）',T),
 ('已验收 星璃 v2-0',P.parent.parent/'img_heros_card_skin_title_supreme_celeste_v2-0.png'),
 ('已验收 艾琳娜 v3-0',P.parent.parent/'img_heros_card_skin_title_supreme_elina_v3-0.png')]
sheet=Image.new('RGB',(1160,100+len(items)*300),(35,35,35));d=ImageDraw.Draw(sheet)
d.text((20,10),'160×64槽：左×3 / 右×4；文字56×27，中心(85,32)，未改代码',font=font,fill='white')
d.text((20,42),'仅离线合成对比；v2-2外框像素及Alpha与v2-1一致',font=font,fill='white')
for i,(label,path) in enumerate(items):
    y=100+i*300;d.text((20,y),label,font=font,fill='white')
    im=Image.open(path).convert('RGBA').resize((160,64),Image.Resampling.LANCZOS)
    z=im.resize((480,192),Image.Resampling.NEAREST);sheet.paste(z,(20,y+40),z)
    im.alpha_composite(text,(57,19));z=im.resize((640,256),Image.Resampling.NEAREST);sheet.paste(z,(510,y+40),z)
sheet.save(P/'阿迪娜_v2-2_新旧底板_叠至尊字.png')
proof=Image.new('RGB',(792,576))
for i,col in enumerate(['white','black']):
    bg=Image.new('RGBA',src.size,col);bg.alpha_composite(Image.open(T).convert('RGBA'))
    proof.paste(bg.resize((792,288),Image.Resampling.NEAREST),(0,288*i))
proof.save(P/'v2-2_白黑底透明复核.png')
receipt={'source':str(S),'output':str(T),'size':[198,72],'alpha_identical':True,'outside_interior_mask_identical':True,
 'modified_pixels':int(np.any(out!=a,axis=2).sum()),'mask_pixels':int(mask.sum()),'measurements':facts,
 'contrast_formula':'WCAG sRGB relative luminance, (Llighter+0.05)/(Ldarker+0.05)',
 'sha256':hashlib.sha256(T.read_bytes()).hexdigest(),'note':'离线候选，未落库；固定文字色按leader(233,89,58)，另按最暗梯度色做文字框保守下限。'}
(P/'contrast_and_invariants.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
m=json.loads((P/'gui-evidence.json').read_text(encoding='utf-8'))
m['targets']={str(T):receipt['sha256']}
m['candidate_verification']=receipt
m['runtime']=[]
m['pending_reason']='本轮仅交leader候选验收；客户端未替换，Unity实机未执行，不声明GUI finish。'
(P/'gui-evidence.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(receipt,ensure_ascii=False,indent=2))
