from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
D=Path(r'D:\X3\tmp\xmas26_door_B')
O=Path('成品')
font=lambda s:ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',s)
def grid(rows,labels,file,size=480):
    b=Image.new('RGB',(size*len(rows[0]),len(rows)*(size+56)),(16,26,43))
    draw=ImageDraw.Draw(b)
    for j,row in enumerate(rows):
        y=j*(size+56)
        for i,label in enumerate(labels[j].split('|')):draw.text((20+i*size,y+10),label,fill='#ddeafe',font=font(23))
        for i,img in enumerate(row):
            a=Image.open(img).convert('RGB')
            a=a.resize((size,round(size*a.height/a.width)),Image.Resampling.LANCZOS)
            b.paste(a,(i*size+(size-a.width)//2,y+56+(size-a.height)//2))
    b.save(file,quality=94)
if (O/'render_tavern.png').exists():
    grid([[Path('../概念/house_0_1254x1254.png'),O/'render_0_0.png'],[D/'high/az045.png',O/'render_28_28.png']],['选定概念|门头 FBX  ·  正面','混元原始楼体  ·  45°|门头 FBX  ·  28°'],O/'vs_concept.png',800)
    for name in ('render_28_28','render_0_0','render_tavern','vs_concept'):
        im=Image.open(O/(name+'.png'))
        im.thumbnail((1550 if name=='render_tavern' else 800,850))
        im.save(D/(name+'.png'))
if (D/'cull/side_l.png').exists():
    grid([[D/'cull'/(n+'.png') for n in names] for names in [('front_q34','back_q34','map'),('top','side_l','side_r')]],['单面检查  /  斜视','顶视及两侧'],D/'cull.jpg',360)
grid([[D/'checkHi/q34_front.png',D/'checkHi/q34_back.png',D/'checkHi/map.png',D/'high/az000.png'],[D/'checkLo/q34_front.png',D/'checkLo/q34_back.png',D/'checkLo/map.png',D/'checkLo/q34_wire.png']],['混元 3.6    /    990,176 三角面    ·    4096 PBR                                  正侧面、背侧面、俯视、正面','Hyper3D    /    5,994 三角面    ·    2048 PBR                                  正侧面、背侧面、俯视、线框'],O/'retopo.jpg')
