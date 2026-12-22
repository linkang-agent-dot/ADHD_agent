from pathlib import Path as P
import json,base64
base=P.cwd().parents[2]/'产出-数值设计'
r=next((base/'X3_12月圣诞节').glob('打飞艇_NIKKE版*/实机落地_Unity/x3ui_原件对照'))
d=base/'X3_挖孔搬运/05_界面重做静态图/_src3/assets/x3'
icons=[p for p in sorted(r.rglob('*.png')) if not p.name.startswith('contact')]+[d/(n+'.png') for n in 'img_cm_anniu_guize img_cm_anniu_return img_cm_anniu1_blue img_Activity_navigation_bg_2 img_cm_bg_2 img_cm_bg_biaoti2 img_cm_bg_iconkuang_gold'.split()]
field=P(P('gr16.path').read_text(encoding='utf8').strip())
data=P('game.src').read_text(encoding='utf-8-sig')
for k,v in [('ARTDATA','C:/Users/linkang/.codex/generated_images/01a27265-604e-7703-bea5-58f165f54645/exec-267e1704-d357-44b0-a03a-3cb06f990695.png'),('FACESHEET','C:/Users/linkang/.codex/generated_images/01a27265-604e-7703-bea5-58f165f54645/exec-c4d7496c-492a-404f-802a-62b0e98078ae.png')]:data=data.replace(k,base64.b64encode(P(v).read_bytes()).decode())
for k,p in [('skypic',P(P('gr13.path').read_text(encoding='utf8').strip())),('chest',icons[36]),('parcel',icons[37]),('ingot',d/'icon_global_gold1.png')]:
 data=data.replace('@'+k,'data:image/png;base64,'+base64.b64encode(p.read_bytes()).decode())
for k,i in dict(field=-1,gift=37,rank=19,rule=72,title=47,goldframe=68,gold=40,blue=74,panel=46,close=51).items():
 p=field if i<0 else icons[i]
 print(k,p.name)
 data=data.replace('@'+k,'data:image/png;base64,'+base64.b64encode(p.read_bytes()).decode())
for i,key in [(17,'afterA'),(18,'afterB'),(19,'afterC'),(20,'afterD'),(14,'highArt'),(15,'orbitArt'),(10,'moonArt')]:
 raw=P(P(f'gr{i}.path').read_text(encoding='utf8')).read_bytes()
 data=data.replace('@'+key,'data:image/png;base64,'+base64.b64encode(raw).decode())
P('全垒打.html').write_text(data,encoding='utf8')
