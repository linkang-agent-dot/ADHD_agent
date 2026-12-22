"""Dedicated coupon dialog geometry, based on the inspected native confirm frame."""
import json
from pathlib import Path

KB=Path(__file__).resolve().parent.parent
OUT=KB/'GUI补齐_20261103'
WT=Path(r'C:\x3p-wt-bf-week3-mech-20261030')
style=json.loads((OUT/'layout_spec.json').read_text(encoding='utf-8'))['styles']
view=dict(name='UIGiftCouponSelect',base='confirm',nodes=[],edits=[])
dark=[.22,.14,.07,1]
def node(path,kind,pos,size,**kw):
    entry=dict(path='Root/'+path,kind=kind,pos=list(pos),size=list(size),**kw)
    if kind=='text':entry.setdefault('color',dark);entry.setdefault('font',30)
    view['nodes'].append(entry)
def text(path,pos,size,value='',font=30):node(path,'text',pos,size,text=value,font=font)
def edit(path,**kw):view['edits'].append(dict(path=path,**kw))
edit('Root',size=[1020,1420])
for name in ['Scroll View','Btns','Toggle']:edit('Root/'+name,active=False)
edit('Root/Title',text='Gift reward coupon',key=False,font=42)
edit('Root/Return',active=True)
node('Pack','container',(0,520),(900,110))
text('Pack/Name',(-145,12),(600,75),'',34)
text('Pack/Price',(335,12),(210,75),'',32)
node('Pack/CurrencyIcon','image',(205,12),(42,42),active=False)
text('Expiry',(0,435),(900,46),'',28)
text('CouponHeading',(0,385),(900,42),'Choose a coupon',32)
node('Coupons','scroll',(0,215),(920,280),content='Root/Coupons/Viewport/Content',viewport='Root/Coupons/Viewport')
node('Coupons/Viewport','container',(0,0),(920,280),clip=True)
node('Coupons/Viewport/Content','grid',(0,0),(900,280),anchor=[.5,1],pivot=[.5,1],cell=[900,125],spacing=[0,10],constraint=1,count=1,fitX=0,fitY=2)
node('Coupons/Viewport/Content/Template','container',(0,0),(900,125),active=False)
row='Coupons/Viewport/Content/Template/'
node(row+'Bg','image',(0,0),(900,125),sprite=style['board'])
node(row+'Selected','image',(0,0),(890,115),sprite=style['board'],color=[.4,.72,1,.45],active=False)
node(row+'Icon','image',(-380,0),(90,90))
text(row+'Name',(-125,15),(350,60),'',30)
text(row+'Held',(175,15),(190,50),'',26)
text(row+'Multiplier',(355,18),(160,55),'',32)
text(row+'Unavailable',(175,-43),(480,34),'Unavailable',24)
node(row+'Select','button',(0,0),(900,125),text='')
edit('Root/'+row+'Select',sprite='',color=[0,0,0,0],raycast=True)
edit('Root/'+row+'Select/Text',active=False)
text('PreviewHeading',(-320,45),(260,42),'Item preview',30)
for name,x,label in [('BaseHeading',70,'Base'),('BonusHeading',220,'Extra'),('TotalHeading',375,'Total')]:text(name,(x,45),(140,42),label,27)
node('Preview','scroll',(0,-145),(920,310),content='Root/Preview/Viewport/Content',viewport='Root/Preview/Viewport')
node('Preview/Viewport','container',(0,0),(920,310),clip=True)
node('Preview/Viewport/Content','grid',(0,0),(900,310),anchor=[.5,1],pivot=[.5,1],cell=[900,110],spacing=[0,10],constraint=1,count=1,fitX=0,fitY=2)
node('Preview/Viewport/Content/Template','container',(0,0),(900,110),active=False)
row='Preview/Viewport/Content/Template/'
node(row+'Bg','image',(0,0),(900,110),sprite=style['board'])
node(row+'Icon','image',(-390,0),(85,85))
text(row+'Name',(-175,0),(300,90),'',28)
for name,x in [('Base',70),('Bonus',220),('Total',375)]:text(row+name,(x,0),(140,80),'',27)
text('Exclusions',(0,-370),(900,100),'',26)
text('State',(0,-470),(900,70),'',27)
node('Buttons','container',(0,-600),(920,110))
for name,x,label in [('NoCoupon',-230,'Continue without coupon'),('Confirm',230,'Use 1 coupon and buy')]:
    node('Buttons/'+name,'button',(x,0),(440,110),text=label,font=30)
    edit('Root/Buttons/'+name+'/Text',color=dark)
spec=dict(version=1,styles=style,views=[view])
data=json.dumps(spec,ensure_ascii=False,indent=2)
(OUT/'coupon_layout_spec.json').write_text(data,encoding='utf-8')
target=WT/'client/Assets/GameMainLogicEditor/SlotMachine/GiftCouponGuiLayout.json'
target.write_text(data,encoding='utf-8')
meta=target.with_suffix('.json.meta')
if not meta.exists():meta.write_text('fileFormatVersion: 2\nguid: 1c11c581476f4235ab2740022c7847d4\nTextScriptImporter:\n  externalObjects: {}\n',encoding='utf-8')
print('COUPON_LAYOUT_NODES',len(view['nodes']))
