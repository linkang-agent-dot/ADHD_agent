from pathlib import Path
from PIL import Image
import json,numpy as np
D=Path(r'D:\X3\tmp\xmas26_door_B')
src=Image.open('_v1_实心门/成品/render_0_0.png').convert('RGB')
a=Image.new('RGB',(1024,1024))
uv={}
def patch(k,region,x,y,w,h):
    piece=src.crop(region).resize((w-16,h-16),Image.Resampling.LANCZOS)
    if k in ("snow","tile"):
        half=piece.resize(((w-16)//2,h-16))
        piece.paste(half,(0,0));piece.paste(half.transpose(Image.Transpose.FLIP_LEFT_RIGHT),(half.width,0))
    a.paste(Image.fromarray(np.pad(np.asarray(piece),((8,8),(8,8),(0,0)),mode='edge')),(x,y))
    uv[k]=[x+9,y+9,w-18,h-18]
patch('window',(326,826,514,1013),0,0,512,512)
patch('pane',(302,1030,494,1091),512,0,512,184)
patch('blue',(142,1032,178,1079),512,184,256,328)
patch('ice',(655,525,881,711),768,184,256,328)
patch('tile',(335,550,533,612),0,512,512,240)
patch('brass',(305,793,527,827),512,512,512,120)
patch('gold',(314,1011,509,1048),512,632,512,120)
patch('snow',(366,645,451,665),0,752,1024,128)
patch('stone',(89,1099,486,1118),0,880,1024,144)
a.save(D/'atlas.png')
(D/'regions.json').write_text(json.dumps(uv))
