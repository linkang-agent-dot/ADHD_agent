# Run from project root. Read-only on ref. Produces diagnostics and the contact sheet.
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import cv2, numpy as np
D=Path('out')
W=Path('work')
R=Path('ref')
names=['Furniture_Door_Skin16','Furniture_Wall_Column_Skin16','Furniture_Floor_15','Furniture_wallpaper_Base_15','icon_jiaju_xmas26_1','icon_jiaju_xmas26_2','icon_jiaju_xmas26_3','img_Activity_xmas26_visit_pack','img_Activity_xmas26_visit_bg','icon_global_xmas26_invitation','preview']
files=[D/(n+'.png') for n in names]
old=[R/'Furniture_Door_Skin_10.png',R/'Furniture_Wall_Column_Skin10.png']
base=[R/'Furniture_Door_Skin06.png',R/'Furniture_Wall_Column_Skin06.png']
def label(p,x,y,t,size=26,color='#cef4ff',bold=False):
    f=ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if bold else '')+'.ttc',size)
    ImageDraw.Draw(p).text((x,y),t,fill=color,font=f,anchor='lt')
def cell(p,file,x,y,w,h,mat=False):
    src=Image.open(file).convert('RGBA')
    scale=min(w/src.width,h/src.height)
    src=src.resize((round(src.width*scale),round(src.height*scale)),Image.Resampling.LANCZOS)
    if mat:ImageDraw.Draw(p).rounded_rectangle([x,y,x+w-1,y+h-1],16,fill='#152a44')
    p.paste(src,(x+(w-src.width)//2,y+(h-src.height)//2),src)
def canvas(w,h):return Image.new('RGB',(w,h),'#071429')
def title(p,y,s,t):
    ImageDraw.Draw(p).rectangle([40,y,47,y+34],fill='#51e7e2')
    label(p,66,y,s,34,'#f3faff',True)
    label(p,480,y+7,t,22,'#8bcadf')
def sheets():
    p=canvas(1828,2412)
    title(p,38,'极光圣夜馆   /   X3','2026  圣诞拜访礼包      ·      冰蓝石材    银霜雕边    暖金窗灯')
    for i,t in enumerate(['01   门与横梁','02   墙与立柱','03   罗盘地板','04   雪花墙纸']):
        x=40+i*442
        cell(p,files[i],x,106,422,422)
        label(p,x,547,t,24)
    cell(p,files[8],40,618,450,800)
    label(p,40,1439,'活动背景   /   540 × 960',22)
    cell(p,files[7],510,618,780,456,True)
    cell(p,files[9],1310,618,478,456,True)
    label(p,510,1090,'礼包陈列   /   空白飘带',23)
    label(p,1310,1090,'圣诞邀请函',23)
    for i,t in enumerate(['地板','墙纸','横梁']):
        x=510+432*i
        cell(p,files[4+i],x,1146,414,272,True)
        label(p,x,1439,'家具图标   /   '+t,22)
    title(p,1525,'UV   /   逐块对照','每对左侧为 Skin06，右侧为 Skin16。两图同尺寸、同朝向。')
    for j in range(2):
        for i,t in enumerate(['Skin06','Skin16']):
            x=40+442*(2*j+i);y=1602
            cell(p,(base if not i else files)[j],x,y,422,422)
            label(p,x,y+440,('墙柱' if j else '门')+'     /     '+t,24,('#839fc1' if not i else '#66f2e9'))
    for i,(x,y,w,h,t) in enumerate([(636,195,388,322,'门旗与倒挂旗'),(452,625,347,374,'门板与直格窗'),(8,0,248,277,'墙柱尖拱窗'),(650,191,374,264,'三角旗与柱头')]):
        j=i//2
        for k,f in enumerate([base[j],files[j]]):
            a=Image.open(f).crop((x,y,x+w,y+h))
            a.thumbnail((204,188),Image.Resampling.LANCZOS)
            p.paste(a,(40+i*442+k*214+(204-a.width)//2,2101+(188-a.height)//2))
        label(p,40+i*442,2317,t,21,'#a8c4de')
    p.save(files[10])
    p=canvas(1520,1208)
    title(p,34,'两代圣诞门头','Skin10   /   2025                                     Skin16   /   2026')
    for j,(pair,pack,t) in enumerate([(old,R/'img_ui_visit_bg02.png','圣诞庆典     ·     红绿冬青、原木、糖果条纹'),(files,files[7],'极光圣夜馆     ·     船舷穹顶、雪花舵轮、弧窗')]):
        y=108+548*j
        label(p,44,y,('Skin10     ' if not j else 'Skin16     ')+t,26,'#ffd69a' if not j else '#75eeff',True)
        cell(p,pack,40,y+52,490,448,True)
        for i in range(2):cell(p,pair[i],550+i*473,y+52,448,448)
    p.save(W/'skin10_vs_skin16.png')
def edges(f):
    a=np.asarray(Image.open(f).convert('RGB'))
    g=cv2.GaussianBlur(cv2.cvtColor(a,cv2.COLOR_RGB2GRAY),(3,3),.75)
    return cv2.Canny(g,30,70,L2gradient=True)>0
def compare(j):
    a,b=edges(base[j]),edges(files[j])
    vis=np.full((1024,1024,3),(7,17,37),np.uint8)
    vis[a]=(255,100,86)
    vis[b]=(57,206,255)
    vis[a&b]=(255,255,255)
    Image.fromarray(vis).save(W/('uv_overlay_'+['door','wall'][j]+'.png'))
    dt=cv2.distanceTransform((~b).astype(np.uint8),cv2.DIST_L2,5)
    areas=([('arch',25,772,287,979),('door',463,635,636,979),('panes',642,669,792,973),('rails',371,76,562,503),('beam',449,0,911,51),('flags',677,194,1024,423),('reverse',631,391,806,506)],[('arches',8,2,251,1020),('shaft',254,0,655,1024),('cap',653,0,929,199),('flags',650,211,810,340),('right',919,297,1023,430),('fan',813,832,1015,1024)])[j]
    for t,x,y,r,s in areas:
        sub=dt[y:s,x:r][a[y:s,x:r]]
        print(t,len(sub),'median,p90,within3',np.round(np.percentile(sub,[50,90]),2),round(100*np.mean(sub<=3),1))
def checks():
    sheets()
    passed=0
    for i,f in enumerate(files):
        p=Image.open(f);p.load()
        target=[(1024,1024)]*4+[(256,256)]*3+[(368,260),(540,960),(256,256),(1828,2412)]
        a=np.asarray(p.convert('RGBA'))[:,:,3]
        corners=a[[0,0,-1,-1],[0,-1,0,-1]].tolist()
        ok=p.size==target[i] and (('A' in p.mode and max(corners)==0 and a.max()==255) if i in (4,5,6,7,9) else a.min()==255)
        print(f.name,p.size,p.mode,corners,'PASS' if ok else 'FAIL')
        passed+=int(ok)
    for i,t in enumerate(['floor','wallpaper']):
        a=np.asarray(Image.open(files[i+2]).convert('RGB'))
        Image.fromarray(np.tile(a,(2,2,1))).save(W/('tile_'+t+'.png'))
        b=a.astype('int16')
        d=[abs(b[0]-b[-1]).max(),abs(b[:,0]-b[:,-1]).max()]
        print(t,'edge max RGB delta',list(map(int,d)))
        passed+=int(max(d)==0)
        compare(i)
    print('File + tile checks:',passed,'passed',13-passed,'failed')
    assert passed==13
if __name__=='__main__': checks()

