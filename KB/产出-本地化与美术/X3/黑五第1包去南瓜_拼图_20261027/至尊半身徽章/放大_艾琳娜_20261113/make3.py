from PIL import Image,ImageDraw,ImageFont
RAW=r'C:/ADHD_agent/KB/产出-本地化与美术/X3/黑五第1包去南瓜_拼图_20261027/至尊半身徽章/_raw/'
def mk(src,k,name,topm=14):
    raw=Image.open(RAW+src).convert('RGBA');bb=raw.split()[3].point(lambda v:255 if v>16 else 0).getbbox()
    side=int(2048/k);x0,y0,x1,y1=bb;cx=(x0+x1)//2;top=int(y0-topm*side/256);left=cx-side//2
    c=Image.new('RGBA',(side,side));c.alpha_composite(raw.crop((max(left,0),max(top,0),min(left+side,2048),min(top+side,2048))),(max(-left,0),max(-top,0)))
    im=c.resize((256,256),Image.LANCZOS);im.save(name)
    b=im.split()[3].point(lambda v:255 if v>16 else 0).getbbox();print(name,'raw',bb,'out',b,'w%.0f%% h%.0f%%'%((b[2]-b[0])/2.56,(b[3]-b[1])/2.56))
for k in (1.2,1.3,1.4): mk('celeste_gen_1.png',k,'cel_%s.png'%k)
def slot(ic):
    s=Image.new('RGBA',(96,96))
    for y in range(96):
        for x in range(96):
            t=(x+y)/190;s.putpixel((x,y),(int(230-40*t),int(80+60*t),int(200+40*t),255))
    s.alpha_composite(ic.resize((88,88),Image.LANCZOS),(4,4));return s.resize((192,192),Image.LANCZOS)
ns=[('凌霜','src/skin.png'),('柳柳','src/skin_liuliu.png'),('阿迪娜','src/skin_adina.png'),('艾琳娜 C(已定)','new_C.png'),('星璃 修前','src/skin_celeste.png'),('星璃 ×1.2','cel_1.2.png'),('星璃 ×1.3','cel_1.3.png'),('星璃 ×1.4','cel_1.4.png')]
f=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',20)
c=Image.new('RGBA',(len(ns)*270,520),(50,50,60,255));d=ImageDraw.Draw(c)
for i,(t,p) in enumerate(ns):
    ic=Image.open(p).convert('RGBA');c.alpha_composite(ic,(i*270+7,10));d.rectangle([i*270+7,10,i*270+263,266],outline=(255,80,80))
    c.alpha_composite(slot(ic),(i*270+39,290));d.text((i*270+40,486),t,font=f,fill='white')
c.save('对比_星璃徽章_修前修后.png')
