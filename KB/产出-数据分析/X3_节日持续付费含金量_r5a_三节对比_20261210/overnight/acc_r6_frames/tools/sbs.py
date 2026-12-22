import sys
from PIL import Image,ImageDraw
rt,dm,out,label=sys.argv[1:5]
a=Image.open(rt).convert('RGB');b=Image.open(dm).convert('RGB')
H=1000
a=a.resize((int(a.width*H/a.height),H));b=b.resize((int(b.width*H/b.height),H))
c=Image.new('RGB',(a.width+b.width+20,H+40),'white');c.paste(a,(0,40));c.paste(b,(a.width+20,40))
d=ImageDraw.Draw(c);d.text((10,10),'RUNTIME (r6 f593082) | '+label,fill='black');d.text((a.width+30,10),'DEMO',fill='black')
c.save(out,quality=88)
