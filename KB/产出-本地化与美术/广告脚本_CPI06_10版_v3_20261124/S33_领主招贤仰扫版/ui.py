# S33 UI overlay generator (matches S15 v9 burned-in UI style)
from PIL import Image, ImageDraw, ImageFont
import os
W,H=720,1280
FB=r'C:\Windows\Fonts\arialbd.ttf'
def F(s): return ImageFont.truetype(FB,s)
RED=(238,60,66); GOLD=(240,205,110); GREEN=(92,214,120); CREAM=(250,243,225)
def canvas(): return Image.new('RGBA',(W,H),(0,0,0,0))
def topbar(left,right,col,prog,bg=(34,8,14,255)):
    im=canvas(); d=ImageDraw.Draw(im)
    d.rounded_rectangle((19,21,702,87),radius=8,fill=bg,outline=col+(255,),width=3)
    d.text((34,33),left,font=F(18),fill=col+(255,))
    w=d.textlength(right,font=F(18)); d.text((686-w,33),right,font=F(18),fill=col+(255,))
    d.rounded_rectangle((32,62,689,77),radius=7,fill=(15,10,14,255))
    if prog>0: d.rounded_rectangle((32,62,32+int(657*prog),77),radius=7,fill=col+(255,))
    return im
def tag(text,col=GOLD,box=(560,94,703,129)):
    im=canvas(); d=ImageDraw.Draw(im)
    d.rounded_rectangle(box,radius=16,fill=(24,16,20,255),outline=col+(255,),width=2)
    w=d.textlength(text,font=F(17)); d.text(((box[0]+box[2]-w)/2,box[1]+8),text,font=F(17),fill=col+(255,))
    return im
def panel(title,sub,col,bg=(40,6,12,235)):
    im=canvas(); d=ImageDraw.Draw(im)
    d.rounded_rectangle((45,963,677,1082),radius=10,fill=bg,outline=col+(255,),width=4)
    f=F(34); w=d.textlength(title,font=f)
    if w>600: f=F(int(34*600/w)); w=d.textlength(title,font=f)
    d.text(((W-w)/2,983),title,font=f,fill=col+(255,))
    w=d.textlength(sub,font=F(17)); d.text(((W-w)/2,1034),sub,font=F(17),fill=CREAM+(255,))
    return im
def buttons(l,r,hl=None,hlcol=(240,214,120)):
    im=canvas(); d=ImageDraw.Draw(im)
    for i,(txt,box) in enumerate(((l,(45,1105,347,1178)),(r,(373,1105,677,1178)))):
        on = (hl==i)
        d.rounded_rectangle(box,radius=8,fill=(hlcol+(255,)) if on else (16,18,24,240),outline=(255,240,190,255) if on else (150,135,100,255),width=3)
        w=d.textlength(txt,font=F(22)); d.text(((box[0]+box[2]-w)/2,box[1]+24),txt,font=F(22),fill=(20,16,10,255) if on else CREAM+(255,))
    return im
def bubble(lines,box=(440,108,683,188)):
    im=canvas(); d=ImageDraw.Draw(im)
    d.rounded_rectangle(box,radius=16,fill=CREAM+(255,),outline=(214,180,120,255),width=3)
    f=F(21); n=len(lines); y=(box[1]+box[3])/2-n*13
    for s in lines:
        w=d.textlength(s,font=f); d.text(((box[0]+box[2]-w)/2,y),s,font=f,fill=(24,18,14,255)); y+=26
    return im
def banner(title,sub,col=GOLD):
    im=canvas(); d=ImageDraw.Draw(im)
    d.rounded_rectangle((45,1000,677,1178),radius=12,fill=(22,16,10,240),outline=col+(255,),width=4)
    d.rounded_rectangle((240,978,480,1022),radius=10,fill=col+(255,))
    w=d.textlength(sub,font=F(20)); d.text(((W-w)/2,988),sub,font=F(20),fill=(30,20,8,255))
    f=F(38); w=d.textlength(title,font=f)
    if w>590: f=F(int(38*590/w)); w=d.textlength(title,font=f)
    d.text(((W-w)/2,1070),title,font=f,fill=CREAM+(255,))
    return im
def save(im,name,d='ui'):
    os.makedirs(d,exist_ok=True); im.save(os.path.join(d,name+'.png')); return os.path.join(d,name+'.png')
if __name__=='__main__':
    bg=Image.open(r'ref\s15_1.0.png').convert('RGBA')
    for im in (topbar('HERO SCAN','APPLICANT 1/3 · SCANNING...',GOLD,0.4),tag('BOOTS  ▲  FACE'),panel('THIEF DETECTED!','STOLEN SILVER FOUND!',RED),buttons('HIRE','REJECT',1),bubble(['Those were','gifts!!'])):
        bg=Image.alpha_composite(bg,im)
    bg.convert('RGB').save('ui_test.jpg',quality=90)
