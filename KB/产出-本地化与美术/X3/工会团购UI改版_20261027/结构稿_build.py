from PIL import Image,ImageDraw,ImageFont
S=2
o=Image.open('orig.png').convert('RGB').resize((433*S,749*S),Image.LANCZOS)
def c(y0,y1,x0=0,x1=433): return o.crop((x0*S,y0*S,x1*S,y1*S))
F=lambda s,b=True:ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc' if b else 'C:/Windows/Fonts/msyh.ttc',s*S)
W,H=433*S,749*S
im=Image.new('RGB',(W,H),(120,80,40))
# background fill from lower bg area
im.paste((105,70,38),(0,0,W,H))
# header compressed: 0..165 -> 0..135
hdr=c(0,165).resize((W,135*S)); im.paste(hdr,(0,0))
d=ImageDraw.Draw(im)
# replace timer
d.rectangle((40*S,58*S,140*S,78*S),fill=(70,45,25))
d.text((42*S,59*S),'1天后开售',font=F(13),fill=(255,230,170))
y=135
# gift box + banner + card top 170..250 (drop 绑定 line which starts ~255)
top=c(172,250); im.paste(top,(0,y*S)); y+=78
# card body texture: sample card area
tex=c(300,320,60,380).resize((340*S,20*S))
body_h=270
im.paste((228,170,92),(25*S,y*S,405*S,(y+body_h)*S))
# left/right borders
d=ImageDraw.Draw(im)
d.rectangle((22*S,y*S,28*S,(y+body_h)*S),fill=(205,150,70)); d.rectangle((400*S,y*S,406*S,(y+body_h)*S),fill=(205,150,70))
# progress bar
by=y+30; x0,x1=60,370
d.rounded_rectangle((x0*S,(by-5)*S,x1*S,(by+5)*S),radius=5*S,fill=(110,70,35))
xs=[60,163,266,370]; cur=0
d.rounded_rectangle((x0*S,(by-5)*S,(xs[0]+25)*S,(by+5)*S),radius=5*S,fill=(120,200,60))
prices=['$49.99','$29.99','$19.99','$17.99']; pts=['20K','120K','400K','800K']
for i,x in enumerate(xs):
    r=11 if i==0 else 8
    d.ellipse(((x-r)*S,(by-r)*S,(x+r)*S,(by+r)*S),fill=(255,215,80) if i==0 else (170,150,120),outline=(90,55,20),width=2*S)
    col=(20,90,30) if i==0 else (90,60,30)
    t=prices[i]; f=F(15 if i==0 else 13)
    w=d.textlength(t,font=f); d.text((x*S-w/2,(by+14)*S),t,font=f,fill=col)
    f2=F(10,False); w=d.textlength(pts[i],font=f2); d.text((x*S-w/2,(by+33)*S),pts[i],font=f2,fill=(110,80,50))
# gift icon at end
gift=c(570,605,30,72).resize((34*S,30*S)); im.paste(gift,((xs[3]+8)*S,(by-32)*S))
d.text(((xs[0]-14)*S,(by-30)*S),'当前',font=F(10),fill=(20,90,30))
# hint + small plus button
hy=by+55
d.text((105*S,hy*S),'还差 95K 积分，降到 ',font=F(12,False),fill=(90,60,30))
d.text((228*S,hy*S),'$29.99',font=F(12),fill=(200,60,30))
d.rounded_rectangle((285*S,(hy-2)*S,345*S,(hy+18)*S),radius=4*S,fill=(60,140,210),outline=(30,80,140),width=S)
d.text((291*S,(hy)*S),'+ 去充值',font=F(11),fill=(255,255,255))
# items row
iy=hy+32
items=c(388,444,103,325); im.paste(items,(103*S,iy*S))
# price button
py=iy+65
d.rounded_rectangle((135*S,py*S,295*S,(py+48)*S),radius=8*S,fill=(240,190,60),outline=(150,100,30),width=2*S)
f=F(11,False); t='$99.99'; w=d.textlength(t,font=f); d.text((215*S-w/2,(py+3)*S),t,font=f,fill=(130,110,90))
d.line(((215*S-w/2-2*S),(py+11)*S,(215*S+w/2+2*S),(py+11)*S),fill=(130,110,90),width=2*S)
f=F(20); t='$49.99'; w=d.textlength(t,font=f); d.text((215*S-w/2,(py+17)*S),t,font=f,fill=(90,45,10))
# card bottom
cb=c(528,550); im.paste(cb,(0,(y+body_h)*S))
# bottom bar
bb=c(640,749); im.paste(bb,(0,640*S))
im.save('layout.png'); print('bottom card y',y+body_h+30)
