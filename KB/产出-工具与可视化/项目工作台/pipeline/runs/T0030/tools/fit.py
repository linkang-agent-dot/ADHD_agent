# 抠好的透明图 -> 按 alpha>8 紧裁 -> 等比放入 W×H 透明画布（四边留 m 像素）。禁拉伸。
import sys
from PIL import Image
src,dst,W,H,m=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
im=Image.open(src).convert("RGBA")
a=im.split()[3].point(lambda v:255 if v>8 else 0)
bb=a.getbbox(); im=im.crop(bb)
r=min((W-2*m)/im.width,(H-2*m)/im.height)
im=im.resize((round(im.width*r),round(im.height*r)),Image.LANCZOS)
c=Image.new("RGBA",(W,H),(0,0,0,0)); c.alpha_composite(im,((W-im.width)//2,(H-im.height)//2))
c.save(dst); print(dst,c.size,"subject",im.size,"crop",bb)
