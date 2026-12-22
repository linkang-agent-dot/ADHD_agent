from PIL import Image, ImageDraw, ImageFont
import pickle
R='C:/ADHD_agent/KB/产出-交互原型/X3_家园人物融合测试_20261021'
C={k:Image.frombytes('RGB',s,b) for k,(b,s) in pickle.load(open(R+'/_src/_cells.pkl','rb')).items()}
F=lambda n,s: ImageFont.truetype('C:/Windows/Fonts/'+n,s)
fb,fm,fs=F('msyhbd.ttc',40),F('msyhbd.ttc',30),F('msyh.ttc',24)
CW,CH,LW,HH,G=600,660,300,70,8
rows=[('ely_a','a 卡通3D渲染','爱莉希雅'),('ely_b','b 手绘厚涂(对照)','爱莉希雅'),('kr_a','a 卡通3D渲染','克里斯塔尔')]
cols=[('45h','stand','4.5头身 · 站'),('45h','sit','4.5头身 · 坐'),('6h','stand','6头身 · 站'),('6h','sit','6头身 · 坐')]
extra=[(('ely_b','master','stand'),'b 原主稿直接放入','(8头身正面立绘)'),(('ely_a','6h','stand','g'),'a·6头身 站','+后期调色'),(('ely_a','6h','sit','g'),'a·6头身 坐','+后期调色'),(('kr_a','45h','stand','g'),'a·克 4.5 站','+后期调色'),(('kr_a','45h','sit','g'),'a·克 4.5 坐','+后期调色')]
TOP=110; W=LW+4*(CW+G); H=TOP+HH+3*(CH+G)+90+CH+60+20
im=Image.new('RGB',(max(W,5*(CW+G)),H),(28,28,32)); d=ImageDraw.Draw(im)
d.text((20,22),'X3 家园人物融合测试 · 总对照（底图=现有装潢套装3D渲染拼的客厅；人物与沙发同比例尺，脚底接地阴影，主光左上）',font=fm,fill=(255,230,150))
d.text((20,66),'每格是同一张全景底图的局部放大；站位/坐位/人物身高在所有格子里完全相同（站高270px、坐高212px @1273×1064全景）',font=fs,fill=(200,200,200))
for j,(p,po,t) in enumerate(cols): d.text((LW+j*(CW+G)+20,TOP+15),t,font=fm,fill=(255,255,255))
for i,(k,t1,t2) in enumerate(rows):
  y=TOP+HH+i*(CH+G); d.text((20,y+CH//2-50),t1,font=fm,fill=(255,210,120) if k!='ely_b' else (170,200,255)); d.text((20,y+CH//2),t2,font=fm,fill=(230,230,230))
  for j,(p,po,t) in enumerate(cols): im.paste(C[(k,p,po)],(LW+j*(CW+G),y))
y=TOP+HH+3*(CH+G)+20; d.text((20,y),'补充：原主稿直接放入 / 后期调色（降饱和18%、降对比12%、偏暖、0.7px柔化）能补多少',font=fm,fill=(255,230,150))
y+=70
for j,(k,t1,t2) in enumerate(extra):
  x=j*(CW+G); im.paste(C[k],(x,y)); d.rectangle((x,y,x+CW,y+56),fill=(0,0,0)); d.text((x+12,y+10),t1+' '+t2,font=fs,fill=(255,255,255))
im.save(R+'/FINAL_总对照.png'); print(im.size)
sm=im.copy(); sm.thumbnail((2000,2000)); sm.save('C:/Users/linkang/AppData/Local/Temp/claude/C--Users-linkang/32916fa1-511b-4c62-a970-b87b97ee916f/scratchpad/grid_small.jpg',quality=85)
