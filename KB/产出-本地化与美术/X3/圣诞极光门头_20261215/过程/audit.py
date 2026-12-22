import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
D=Path('成品');W=Path('过程')
def cases():
 table={}
 for part in ['Door_Skin16','Wall_Column_Skin16','Floor_15','wallpaper_Base_15']:table['Furniture_'+part]=(1024,1024)
 for n in ['icon_jiaju_xmas26_1','icon_jiaju_xmas26_2','icon_jiaju_xmas26_3','icon_global_xmas26_invitation']:table[n]=(256,256)
 table['img_Activity_xmas26_visit_pack']=(368,260)
 table['img_Activity_xmas26_visit_bg']=(540,960)
 table.update(render_28_28=(1280,1280),render_0_0=(1280,1280),render_tavern=(3456,800),render_vs=(2880,875))
 return table
def run():
 table=cases()
 for n,size in table.items():
    p=Image.open(D/(n+'.png'));p.load();assert p.size==size,n
    a=np.asarray(p.convert('RGBA'))[:,:,3];corners=a[[0,0,-1,-1],[0,-1,0,-1]].tolist()
    if n.startswith('icon') or n.endswith('pack'):assert 'A' in p.mode and max(corners)==0 and a.max()==255
    if n.endswith('bg'):assert a.min()==255
    print(n,size,p.mode,corners)
    if n.endswith('_15'):
        a=np.asarray(p)
        assert np.array_equal(a[0],a[-1]) and np.array_equal(a[:,0],a[:,-1])
        Image.fromarray(np.tile(a,(2,2,1))).resize((900,900),Image.Resampling.LANCZOS).save(W/('tile_'+n+'.png'))
 a=np.array(Image.open(D/'render_tavern.png'))[:,:,3]
 span=a[460:536,125:3320]
 assert (span[:,:1515]>0).all() and (span[:,1695:]>0).all()
 assert (a[460:536,1675:1780]==0).all()
 print('Side spans opaque and open arch transparent')
 lines=(W/'gap.txt').read_text('utf8').splitlines()
 result={float(s.split()[0]):s.split()[1] for s in [r[2:].strip() for r in lines if r.startswith('x=')]}
 for x in [0.,.3,.5,.6,.7]:assert result[x][:21]=='.'*21
 print('gap.py five columns passed')
 assert len(list(D.glob('*')))==18
 print('14 png + 2 tile + 1 assembly + 1 manifest passed')
 p=Image.new('RGB',(1610,1050),'#08172b')
 def paste(name,x,y,w,h):
    a=Image.open(D/(name+'.png')).convert('RGBA');a.thumbnail((w,h),Image.Resampling.LANCZOS);p.paste(a,(x+(w-a.width)//2,y+(h-a.height)//2),a)
 paste('img_Activity_xmas26_visit_bg',29,45,540,960)
 paste('img_Activity_xmas26_visit_pack',634,75,368,260)
 paste('icon_global_xmas26_invitation',1138,70,256,256)
 for i in range(3):paste('icon_jiaju_xmas26_'+str(i+1),620+327*i,372,256,256)
 paste('render_tavern',606,680,970,290)
 p.save(W/'ui_review.png')
if __name__=='__main__':run()
