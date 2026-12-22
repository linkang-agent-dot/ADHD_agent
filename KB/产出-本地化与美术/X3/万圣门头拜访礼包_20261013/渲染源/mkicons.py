from PIL import Image, ImageFilter, ImageDraw
import numpy as np
def fit(im, box=232, canvas=256, yoff=0):
    im=im.crop(im.getbbox()); im.thumbnail((box,box), Image.LANCZOS)
    c=Image.new('RGBA',(canvas,canvas),(0,0,0,0)); c.alpha_composite(im,((canvas-im.width)//2,(canvas-im.height)//2+yoff)); return c
def shadow(c, op=110, blur=6, dy=8):
    a=c.split()[3]; sh=Image.new('RGBA',c.size,(0,0,0,0)); sh.putalpha(a.point(lambda v: op if v>0 else 0))
    sh=sh.filter(ImageFilter.GaussianBlur(blur)); out=Image.new('RGBA',c.size,(0,0,0,0)); out.alpha_composite(sh,(0,dy)); out.alpha_composite(c); return out
def outline(c, col=(40,22,50,255), w=3):
    a=np.array(c.split()[3]); m=Image.fromarray(((a>20)*255).astype('uint8')).filter(ImageFilter.MaxFilter(w*2+1))
    o=Image.new('RGBA',c.size,col); o.putalpha(m); out=Image.new('RGBA',c.size,(0,0,0,0)); out.alpha_composite(o); out.alpha_composite(c); return out
# floor: add thickness slab under the diamond
fl=Image.open('floor13_v0.png').convert('RGBA'); fl=fl.crop(fl.getbbox())
th=int(fl.height*0.06); base=Image.new('RGBA',(fl.width,fl.height+th),(0,0,0,0))
a=fl.split()[3]; side=Image.new('RGBA',fl.size,(120,70,30,255)); side.putalpha(a)
for d in range(th,0,-1): base.alpha_composite(side,(0,d))
base.alpha_composite(fl,(0,0))
floor=shadow(outline(fit(base,226,yoff=-6),(70,40,20,255),2),90,7,10)
# wallpaper: front render -> perspective panel w/ thickness
wp=Image.open('wall13_f0.png').convert('RGBA'); wp=wp.crop(wp.getbbox()).convert('RGB').resize((300,300))
W,H=300,300
dst=Image.new('RGBA',(360,360),(0,0,0,0))
# perspective: right edge shorter
coeffs=None
def find_coeffs(pa, pb):
    m=[]
    for p1,p2 in zip(pa,pb):
        m.append([p1[0],p1[1],1,0,0,0,-p2[0]*p1[0],-p2[0]*p1[1]]); m.append([0,0,0,p1[0],p1[1],1,-p2[1]*p1[0],-p2[1]*p1[1]])
    A=np.array(m,dtype=float); B=np.array(pb).reshape(8); return np.linalg.solve(A,B).tolist()
quad=[(30,20),(320,40),(320,330),(30,345)]
src=[(0,0),(W,0),(W,H),(0,H)]
c=find_coeffs(quad,src)
warped=wp.convert('RGBA').transform((360,360),Image.PERSPECTIVE,c,Image.BICUBIC)
mask=Image.new('L',(360,360),0); ImageDraw.Draw(mask).polygon(quad,fill=255); warped.putalpha(mask)
edge=Image.new('RGBA',(360,360),(0,0,0,0)); d=ImageDraw.Draw(edge)
d.polygon([(320,40),(334,30),(334,318),(320,330)],fill=(110,60,130,255)); d.polygon([(30,345),(320,330),(334,318),(44,333)],fill=(80,40,95,255))
d.polygon([(30,20),(44,10),(334,30),(320,40)],fill=(150,100,170,255))
dst.alpha_composite(edge); dst.alpha_composite(warped)
wall=shadow(outline(fit(dst,224),(50,25,60,255),2),90,7,8)
# beam: assembled door
door=shadow(fit(Image.open('door13_v0.png').convert('RGBA'),236),100,6,6)
doorF=shadow(fit(Image.open('door13_v1.png').convert('RGBA'),240),100,6,6)
floor.save('icon_jiaju_hw26_1.png'); wall.save('icon_jiaju_hw26_2.png'); door.save('icon_jiaju_hw26_3.png')
# book = front-ish ; suit = mirrored iso like anniv2_3_suit (suit is mirror of _3)
doorF.save('icon_jiaju_hw26_3_book.png'); door.transpose(Image.FLIP_LEFT_RIGHT).save('icon_jiaju_hw26_3_suit.png')
ref=['icon_jiaju_anniv2_1.png','icon_jiaju_anniv2_2.png','icon_jiaju_anniv2_3.png','icon_jiaju_anniv2_3_book.png','icon_jiaju_anniv2_3_suit.png']
new=['icon_jiaju_hw26_1.png','icon_jiaju_hw26_2.png','icon_jiaju_hw26_3.png','icon_jiaju_hw26_3_book.png','icon_jiaju_hw26_3_suit.png']
S=Image.new('RGBA',(256*5,512),(60,60,60,255))
for i,(r,n) in enumerate(zip(ref,new)):
    S.alpha_composite(Image.open(r).convert('RGBA'),(i*256,0)); S.alpha_composite(Image.open(n).convert('RGBA'),(i*256,256))
S.save('icons_compare.png')
