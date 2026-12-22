from compare import *
ms=build('A')
target(1332,758)
img=Image.new('RGB',(1920,1080),navy)
header(img,'玛琳娜   /   现役模型与球服原画','实际 FBX 与原始贴图    /    同一模型三个角度','MODEL STUDY     A')
d=ImageDraw.Draw(img)
for j in range(4):
 x=46+j*461
 img.paste(scene(444,758,j==0 or j==3),(x,168))
 if j==0:place(img,ref,(x+2,188,440,718))
 else:
  raw=render(ms,img,int(j==3),[0,0,-78,0][j]);img.paste(raw.crop((507,168,951,926)),(x,168))
 label(d,(x+4,951),['R','A','A','A'][j],['33 号球服','正面','侧面','面部近景'][j],['已批准立绘','2,524 三角面','50 根骨骼','512 × 512 贴图'][j],gold if j==0 else soft)
img.save('A_原模型核对.png');img.resize((900,506)).save('ap.jpg',quality=94)
