import sys
from PIL import Image
src,dst=sys.argv[1],sys.argv[2]; S=int(sys.argv[3]) if len(sys.argv)>3 else 2
im=Image.open(src).convert('RGBA'); W,H=im.size; out=Image.new('RGBA',(W*S*2,H*S))
for k,c in enumerate([(30,30,40,255),(235,235,235,255)]):
    bg=Image.new('RGBA',(W,H),c); bg.alpha_composite(im); out.paste(bg.resize((W*S,H*S),Image.LANCZOS),(k*W*S,0))
out.save(dst)
