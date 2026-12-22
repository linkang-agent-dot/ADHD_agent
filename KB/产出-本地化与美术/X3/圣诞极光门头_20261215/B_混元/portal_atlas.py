from PIL import Image
import numpy as np
from pathlib import Path
base=Path('_v1_实心门/成品')
f='Furniture_Door_Skin16B.png'
tex=Image.open(base/f).convert('RGB')
a=Image.new('RGB',(1024,1024))
a.paste(tex.resize((928,1024),Image.Resampling.LANCZOS))
front=Image.open(base/'render_0_0.png').convert('RGB')
for j,box in enumerate([(398,792,422,823),(302,1030,490,1099),(615,901,660,1032),(137,1035,177,1070)]):
    p=front.crop(box).resize((88,248),Image.Resampling.LANCZOS)
    if j==1:
        p=Image.new("RGB",(88,248))
        p.paste(front.crop((118,1026,186,1085)).resize((88,248)))
        for y in [1,210]:p.paste(front.crop((320,1014,470,1045)).resize((88,22)),(0,y))
        p.paste(front.crop((320,1098,510,1118)).resize((88,16)),(0,232))
        p=Image.fromarray((np.asarray(p)*.66).astype("uint8"))
    a.paste(Image.fromarray(np.pad(np.asarray(p),((4,4),(4,4),(0,0)),mode='edge')),(928,256*j))
a.save(Path('成品')/f)
