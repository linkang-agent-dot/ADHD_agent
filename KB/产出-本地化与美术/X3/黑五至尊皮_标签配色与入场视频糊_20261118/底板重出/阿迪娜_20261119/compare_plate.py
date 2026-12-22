"""Reproduce the approved green-key and 160x64 text-overlay comparison."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import argparse, json, numpy as np

HERE=Path(__file__).parent
FONT=Path(r'C:\Windows\Fonts\msyhbd.ttc')

def keyed(src, dst):
    im=Image.open(src).convert('RGB')
    a=np.asarray(im).astype(float)
    d=a[:,:,1]-np.maximum(a[:,:,0],a[:,:,2])
    alpha=np.clip((110-d)/85,0,1)
    alpha[d<=25]=1
    rgba=np.dstack((a,alpha*255)).astype('uint8')
    im=Image.fromarray(rgba)
    bb=im.getchannel('A').getbbox()
    if not bb: raise ValueError('No plate foreground')
    im=im.crop(bb)
    im.thumbnail((196,70),Image.Resampling.LANCZOS)
    out=Image.new('RGBA',(198,72))
    out.alpha_composite(im,((198-im.width)//2,(72-im.height)//2))
    x=np.asarray(out).copy()
    diff=x[:,:,1].astype(int)-np.maximum(x[:,:,0],x[:,:,2]).astype(int)
    x[diff>90,3]=0
    mask=(diff>20)&(diff<=90)
    x[mask,1]=np.maximum(x[:,:,0],x[:,:,2])[mask]
    Image.fromarray(x).save(dst)
    return bb

def glyph():
    font=ImageFont.truetype(str(FONT),28)
    bb=font.getbbox('至尊')
    mask=Image.new('L',(bb[2]-bb[0],bb[3]-bb[1]))
    ImageDraw.Draw(mask).text((-bb[0],-bb[1]),'至尊',font=font,fill=255)
    mask=mask.resize((56,27),Image.Resampling.LANCZOS)
    grad=Image.new('RGBA',mask.size)
    pix=grad.load()
    for y in range(27):
        t=y/26
        rgb=tuple(round(x+(z-x)*t) for x,z in zip((255,112,52),(214,54,30)))
        for x in range(56): pix[x,y]=(*rgb,mask.getpixel((x,y)))
    return grad

def comparison(candidates):
    labels=[('阿迪娜 原版',HERE/'adina_original.png')]
    labels += [(p.stem,p) for p in candidates]
    labels += [('已验收 星璃 v2-0',HERE.parent/'img_heros_card_skin_title_supreme_celeste_v2-0.png'),
               ('已验收 艾琳娜 v3-0',HERE.parent/'img_heros_card_skin_title_supreme_elina_v3-0.png')]
    font=ImageFont.truetype(str(FONT),21)
    sheet=Image.new('RGB',(1160,100+len(labels)*300),(35,35,35))
    d=ImageDraw.Draw(sheet)
    d.text((20,10),'160×64槽：左×3 / 右×4；文字56×27，中心(85,32)，未改代码',font=font,fill='white')
    d.text((20,42),'左：无字底板 / 右：原橙红字叠加；仅离线几何对比，非实机截图',font=font,fill='white')
    g=glyph()
    for i,(label,path) in enumerate(labels):
        y=100+i*300
        d.text((20,y),label,font=font,fill='white')
        im=Image.open(path).convert('RGBA').resize((160,64),Image.Resampling.LANCZOS)
        native=im.resize((480,192),Image.Resampling.NEAREST)
        sheet.paste(native,(20,y+40),native)
        im.alpha_composite(g,(57,19))
        im=im.resize((640,256),Image.Resampling.NEAREST)
        sheet.paste(im,(510,y+40),im)
    sheet.save(HERE/'阿迪娜_新旧底板_叠至尊字.png')
    proof=Image.new('RGB',(198*4,72*len(candidates)*4*2))
    for i,p in enumerate(candidates):
        im=Image.open(p).convert('RGBA')
        for k,color in enumerate(['white','black']):
            bg=Image.new('RGBA',im.size,color); bg.alpha_composite(im)
            proof.paste(bg.resize((792,288),Image.Resampling.NEAREST),(0,(i*2+k)*288))
    proof.save(HERE/'阿迪娜_白黑底透明复核.png')

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('raw',nargs='+',type=Path)
    ap.add_argument('--version',default='v1')
    args=ap.parse_args()
    candidates=[]; records=[]
    for i,p in enumerate(args.raw):
        dst=HERE/f'img_heros_card_skin_title_supreme_adina_{args.version}-{i}.png'
        bb=keyed(p,dst)
        records.append(dict(raw=str(p),processed=str(dst),raw_foreground_bbox=bb))
        candidates.append(dst)
    comparison(candidates)
    (HERE/'candidate_manifest.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(records,ensure_ascii=False,indent=2))
