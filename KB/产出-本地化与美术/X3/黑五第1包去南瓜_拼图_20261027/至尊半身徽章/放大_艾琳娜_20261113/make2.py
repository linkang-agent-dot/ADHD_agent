from PIL import Image,ImageDraw,ImageFont
raw=Image.open(r'C:/ADHD_agent/KB/产出-本地化与美术/X3/黑五第1包去南瓜_拼图_20261027/至尊半身徽章/_raw/elina_gen_1.png').convert('RGBA')
bb=raw.split()[3].point(lambda v:255 if v>16 else 0).getbbox();print('raw bbox',bb)
cur=Image.open('src/skin_elina.png').convert('RGBA')
def mk(k,name,topm=14):
    side=int(2048/k);x0,y0,x1,y1=bb;cx=(x0+x1)//2
    top=int(y0-topm*side/256);left=cx-side//2
    c=Image.new('RGBA',(side,side));c.alpha_composite(raw.crop((max(left,0),max(top,0),min(left+side,2048),min(top+side,2048))),(max(-left,0),max(-top,0)))
    im=c.resize((256,256),Image.LANCZOS);im.save(name)
    b=im.split()[3].point(lambda v:255 if v>16 else 0).getbbox();print(name,b,'w%.0f%% h%.0f%%'%((b[2]-b[0])/2.56,(b[3]-b[1])/2.56))
    return im
# sanity: k=1 should reproduce current
mk(1.0,'chk_k1.png',topm=26)
C=mk(1.3,'new_C.png');D=mk(1.5,'new_D.png')
def slot(ic):
    s=Image.new('RGBA',(96,96))
    for y in range(96):
        for x in range(96):
            t=(x+y)/190;s.putpixel((x,y),(int(230-40*t),int(80+60*t),int(200+40*t),255))
    s.alpha_composite(ic.resize((88,88),Image.LANCZOS),(4,4));return s.resize((192,192),Image.LANCZOS)
ns=[('凌霜','src/skin.png'),('柳柳','src/skin_liuliu.png'),('阿迪娜','src/skin_adina.png'),('星璃','src/skin_celeste.png'),('艾琳娜 现(修前)','src/skin_elina.png'),('艾琳娜 C ×1.3','new_C.png'),('艾琳娜 D ×1.5','new_D.png')]
f=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',20)
c=Image.new('RGBA',(len(ns)*270,520),(50,50,60,255));d=ImageDraw.Draw(c)
for i,(t,p) in enumerate(ns):
    ic=Image.open(p).convert('RGBA');c.alpha_composite(ic,(i*270+7,10));d.rectangle([i*270+7,10,i*270+263,266],outline=(255,80,80))
    c.alpha_composite(slot(ic),(i*270+39,290));d.text((i*270+40,486),t,font=f,fill='white')
c.save('对比_艾琳娜徽章_修前修后.png')
