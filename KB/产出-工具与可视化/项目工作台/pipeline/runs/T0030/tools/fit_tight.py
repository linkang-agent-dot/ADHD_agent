# 紧裁（alpha>8 包围盒，四边留 pad 像素），等比缩到能放进 BW×BH 盒的最大尺寸；画布=主体比例。打印 Contain 后的槽位。
import sys
from PIL import Image
src,dst,BW,BH,pad=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
im=Image.open(src).convert("RGBA")
bb=im.split()[3].point(lambda v:255 if v>8 else 0).getbbox(); im=im.crop(bb)
p=round(max(im.size)*pad/max(BW,BH))
c=Image.new("RGBA",(im.width+2*p,im.height+2*p),(0,0,0,0)); c.alpha_composite(im,(p,p))
r=min(BW/c.width,BH/c.height); c=c.resize((round(c.width*r),round(c.height*r)),Image.LANCZOS)
c.save(dst); print(f"{dst}\t{c.width}x{c.height}")
