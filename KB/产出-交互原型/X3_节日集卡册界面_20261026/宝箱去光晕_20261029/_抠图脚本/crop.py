import sys
from PIL import Image, ImageDraw
src,dst,x0,y0,x1,y1=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:7]); S=6
im=Image.open(src).convert('RGBA'); bg=Image.new('RGBA',im.size,(0,140,0,255)); bg.alpha_composite(im)
c=bg.crop((x0,y0,x1,y1)).resize(((x1-x0)*S,(y1-y0)*S),Image.NEAREST); d=ImageDraw.Draw(c)
for v in range((x0//8+1)*8,x1,8):
    d.line([((v-x0)*S,0),((v-x0)*S,c.height)],fill=(255,255,255) if v%32==0 else (90,90,90)); d.text(((v-x0)*S+2,2),str(v),fill=(255,255,255))
for v in range((y0//8+1)*8,y1,8):
    d.line([(0,(v-y0)*S),(c.width,(v-y0)*S)],fill=(255,255,255) if v%32==0 else (90,90,90)); d.text((2,(v-y0)*S+2),str(v),fill=(255,255,255))
c.save(dst)
