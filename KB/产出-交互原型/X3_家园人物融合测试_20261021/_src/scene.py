from PIL import Image, ImageDraw
import sys
R=r'C:\ADHD_agent\KB\产出-交互原型\X3_家园人物融合测试_20261021'
SU=R+r'\_src\suit'
def sp(n): return Image.open(SU+r'\FurnitureSuitPreview%s.png'%n).convert('RGBA')
K=1.9
room=sp('29').convert('RGB').crop((190,80,860,640)); room=room.resize((int(room.width*K),int(room.height*K)),Image.LANCZOS).convert('RGBA')
s03=sp('03'); s04=sp('04')
fire=s03.crop((244,80,776,494))
sofa=s04.crop((281,246,554,470))
book=s04.crop((556,137,753,444))
FS=float(sys.argv[1]) if len(sys.argv)>1 else 1.0
def sc(im): return im.resize((int(im.width*FS),int(im.height*FS)),Image.LANCZOS)
fire,sofa,book=sc(fire),sc(sofa),sc(book)
# positions: bottom-center anchors
def put(im,cx,by): room.alpha_composite(im,(int(cx-im.width/2),int(by-im.height)))
import json
P=json.loads(sys.argv[2]) if len(sys.argv)>2 else {"book":[960,560],"fire":[720,560],"sofa":[520,700]}
put(book,*P['book']);put(fire,*P['fire']);put(sofa,*P['sofa'])
room.convert('RGB').save(R+r'\_src\sceneA_base.png')
print(room.size, 'sofa',sofa.size)
