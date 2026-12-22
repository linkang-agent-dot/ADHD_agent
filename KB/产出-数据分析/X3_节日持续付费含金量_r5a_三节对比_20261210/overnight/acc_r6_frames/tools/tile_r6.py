import sys,glob,os
from PIL import Image,ImageDraw
src,dst,per=sys.argv[1],sys.argv[2],12
fs=sorted(glob.glob(os.path.join(src,'f_*.jpg')))
os.makedirs(dst,exist_ok=True)
for k in range(0,len(fs),per):
    ims=[Image.open(f) for f in fs[k:k+per]]
    w,h=300,int(ims[0].height*300/ims[0].width)
    sheet=Image.new('RGB',(w*6,h*2),'black')
    for i,im in enumerate(ims):
        im=im.resize((w,h));d=ImageDraw.Draw(im);n=int(os.path.basename(fs[k+i])[2:5])-1
        d.rectangle([0,0,60,22],fill='black');d.text((4,4),f'{n}s',fill='yellow')
        sheet.paste(im,((i%6)*w,(i//6)*h))
    sheet.save(os.path.join(dst,f't_{k//per:02d}.jpg'),quality=85)
