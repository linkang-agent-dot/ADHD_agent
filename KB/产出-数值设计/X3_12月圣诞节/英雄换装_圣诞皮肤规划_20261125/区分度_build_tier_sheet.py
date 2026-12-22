import sys
from PIL import Image, ImageDraw, ImageFont
F="C:/x3-project/client/Assets/Res/UI/Spirits/Role/FullLength/"
pairs=[("凌霜 周年",["Role_F_43_Skin02","Role_F_43_Skin03"]),("柳柳 周年",["Role_F_14","Role_F_14_Skin02"]),
("阿迪娜 万圣",["Role_F_22_Skin03","Role_F_22_Skin04"]),("夜玫瑰 万圣",["Role_F_42_Skin02","Role_F_42_Skin03"]),
("艾琳娜 黑五",["Role_F_47_Skin02","Role_F_47_Skin03"]),("星璃 黑五",["Role_F_44_Skin03","Role_F_44_Skin04"])]
H=820; font=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",28)
def load(n):
    im=Image.open(F+n+".png").convert("RGBA"); bb=im.getbbox(); im=im.crop(bb)
    im=im.resize((int(im.width*H/im.height),H)); bg=Image.new("RGBA",im.size,(40,44,56,255)); bg.alpha_composite(im); return bg.convert("RGB")
out=sys.argv[1]; sel=[pairs[int(i)] for i in sys.argv[2].split(",")]
tiles=[]
for name,ns in sel:
    ims=[load(n) for n in ns]; w=sum(i.width for i in ims)+20
    t=Image.new("RGB",(w,H+50),(20,22,28)); d=ImageDraw.Draw(t); x=0
    for lab,i in zip(["传说","至尊"],ims):
        t.paste(i,(x,50)); d.text((x+8,8),f"{name} {lab}",font=font,fill=(255,220,150)); x+=i.width+20
    tiles.append(t)
W=sum(t.width for t in tiles)+30*(len(tiles)-1); sh=Image.new("RGB",(W,H+50),(20,22,28)); x=0
for t in tiles: sh.paste(t,(x,0)); x+=t.width+30
sh.save(out,quality=88); print(sh.size)
