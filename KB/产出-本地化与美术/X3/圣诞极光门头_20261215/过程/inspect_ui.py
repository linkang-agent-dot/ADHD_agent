from PIL import Image,ImageDraw
from pathlib import Path
import sys
p=Image.new('RGB',(1260,910),'#192d45');draw=ImageDraw.Draw(p)
for i,(f,x,y,w,h) in enumerate([('img_Activity_xmas26_visit_bg',204,265,140,115),('img_Activity_xmas26_visit_pack',134,115,100,85),('icon_jiaju_xmas26_3',78,100,110,113)]):
 a=Image.open(Path(sys.argv[1])/(f+'.png')).crop((x,y,x+w,y+h)).convert('RGBA').resize((3*w,3*h))
 p.paste(a,(420*i,20),a)
 for j in range(x,x+w):
    if j%10==0:draw.text((420*i+(j-x)*3,3),str(j));draw.line((420*i+(j-x)*3,16,420*i+(j-x)*3,20))
 for j in range(y,y+h):
    if j%10==0:draw.text((420*i,20+(j-y)*3),str(j))
for i,f in enumerate(['../黑五黑金门头_20261019/成品_Skin14/unity渲染/door13_28_28.png','过程/10.png',sys.argv[1]+'/render_28_28.png']):
 a=Image.open(f).convert('RGBA');a=a.crop(a.getbbox());a.thumbnail((408,400));p.paste(a,(i*420,400),a)
p.save('过程/'+sys.argv[2]+'.png')
