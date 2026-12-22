# 三栏对比图：原件 | demo 当前 | 差异文字
import sys
from PIL import Image, ImageDraw, ImageFont
def tri(orig, cur, notes, out, title):
    H=1100
    def fit(p):
        im=Image.open(p).convert('RGB'); r=H/im.height; return im.resize((int(im.width*r),H))
    a=fit(orig); b=fit(cur); W=a.width+b.width+620+40
    c=Image.new('RGB',(W,H+70),(24,24,30)); d=ImageDraw.Draw(c)
    f=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',26); fs=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',22)
    d.text((10,10),title,fill=(255,220,150),font=f)
    d.text((10,44),'原件',fill=(180,220,255),font=fs); d.text((a.width+20,44),'demo 当前',fill=(180,220,255),font=fs); d.text((a.width+b.width+40,44),'差异',fill=(255,150,150),font=fs)
    c.paste(a,(0,70)); c.paste(b,(a.width+20,70))
    x=a.width+b.width+40; y=80
    for n in notes:
        line=''; 
        for ch in n:
            if d.textlength(line+ch,font=fs)>600: d.text((x,y),line,fill=(235,235,235),font=fs); y+=30; line='  '
            line+=ch
        d.text((x,y),line,fill=(235,235,235),font=fs); y+=42
    c.save(out)
if __name__=='__main__':
    import json; a=json.loads(open(sys.argv[1],encoding='utf-8').read())
    for t in a: tri(t['o'],t['c'],t['n'],t['out'],t['t'])
