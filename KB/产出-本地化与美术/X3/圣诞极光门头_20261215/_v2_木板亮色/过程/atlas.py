from PIL import Image
from pathlib import Path
W=Path('过程/gpt')
tiles=[]
for key in ['metals','front','detail','stone','wall']:
 im=Image.open(next(W.glob(key+'_0_*'))).convert('RGB')
 for j in range(4):
    x,y=(j%2)*im.width//2,(j//2)*im.height//2
    tiles.append(im.crop((x+5,y+5,x+im.width//2-5,y+im.height//2-5)).resize((256,256),Image.Resampling.LANCZOS))
for part,ind in [('Door',range(16)),('Wall_Column',[0,1,2,3,16,17,6,7,8,9,10,11,12,13,18,19])]:
 p=Image.new('RGB',(1024,1024))
 for i,k in enumerate(ind):p.paste(tiles[k],(i%4*256,i//4*256))
 p.save('成品/Furniture_'+part+'_Skin16.png')
