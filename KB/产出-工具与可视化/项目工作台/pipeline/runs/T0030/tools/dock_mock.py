# 按 UICollectCardHost.Festival.cs 的页签坐标(136x151 页签, 图标 Contain 盒)拼「改前/改后」页签栏模拟图。仅预览用，不进工程。
import sys, argparse
from PIL import Image, ImageDraw, ImageFont
R="C:/x3-project/client/Assets/Res/"
DARK=R+"UI/Spirits/ActivityImg_Download/img_Activity_Christmas_btn_2.png"
LIGHT=R+"UI/Spirits/ActivityImg_Download/img_Activity_Christmas_btn_3.png"
CC=R+"UI/CollectCard/"
ap=argparse.ArgumentParser(); ap.add_argument("--pass_icon"); ap.add_argument("--skin_icon"); ap.add_argument("--out"); ap.add_argument("--scale",type=float,default=2)
a=ap.parse_args()
S=a.scale
font=ImageFont.truetype("C:/Windows/Fonts/msyhbd.ttc",int(22*S))
def contain(img,box):
    x,y,w,h=box; r=min(w/img.width,h/img.height); nw,nh=max(1,round(img.width*r*S)),max(1,round(img.height*r*S))
    return img.resize((nw,nh),Image.LANCZOS),(round((x+(w-img.width*r)/2)*S),round((y+(h-img.height*r)/2)*S))
def tab(icon,box,label,selected,crop_center=False):
    t=Image.new("RGBA",(round(136*S),round(151*S)),(0,0,0,0))
    bg=Image.open(LIGHT if selected else DARK).convert("RGBA").resize(t.size,Image.LANCZOS); t.alpha_composite(bg)
    im=Image.open(icon).convert("RGBA")
    if crop_center:  # 旧圣夜换装：方形头像被 Contain 进 72x77
        pass
    ic,pos=contain(im,box); t.alpha_composite(ic,pos)
    d=ImageDraw.Draw(t); w=d.textlength(label,font=font)
    d.text(((t.width-w)/2,round(104*S)),label,font=font,fill=(255,255,255,255),stroke_width=int(2*S),stroke_fill=(90,20,20,255))
    return t
def row(items):
    W=sum(i.width for i in items)+round(8*S)*(len(items)+1); H=items[0].height+round(16*S)
    r=Image.new("RGBA",(W,H),(30,40,70,255)); x=round(8*S)
    for i in items: r.alpha_composite(i,(x,round(8*S))); x+=i.width+round(8*S)
    return r
BOX=(28,25,81,74)
before=row([tab(CC+"UI/Xmas/xmas_bp_storybook.png",(38,22,60,78),"纪念令",False),
            tab(CC+"pack_flawless.png",(28,25,81,74),"开卡包",False),
            tab(CC+"UI/Xmas/skin_liuliu_icebell_avatar.png",(32,22,72,77),"圣夜换装",True),
            tab(CC+"pack_retail.png",(28,26,81,71),"特惠礼包",False)])
after=row([tab(a.pass_icon,BOX,"纪念令",False),
           tab(CC+"pack_flawless.png",(28,25,81,74),"开卡包",False),
           tab(a.skin_icon,BOX,"圣夜换装",True),
           tab(CC+"pack_retail.png",(28,26,81,71),"特惠礼包",False)])
lf=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",int(16*S))
out=Image.new("RGBA",(before.width,before.height*2+round(60*S)),(20,20,28,255))
d=ImageDraw.Draw(out)
d.text((10,4),"改前（现网）",font=lf,fill="white"); out.alpha_composite(before,(0,round(28*S)))
d.text((10,before.height+round(32*S)),"改后（新图标，Contain 盒 28,25,81,74 同开卡包）",font=lf,fill="white")
out.alpha_composite(after,(0,before.height+round(58*S)))
out.convert("RGB").save(a.out); print(a.out,out.size)
