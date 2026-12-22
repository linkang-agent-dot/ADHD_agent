"""One layout specification shared by the offline YAML assembler and the Unity Builder."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent/'GUI补齐_20261103'
STYLE={'button':'7ac13961e56a10f42a29fe5caa1b1245','board':'70769543310c0f247a118cbce5edbd54','dot':'5144108452c9ccd4a8a020bb65782d41'}
views=[]
def view(name,base='existing'):
 v=dict(name=name,base=base,edits=[],nodes=[]);views.append(v);return v
def edit(v,path,**kw):v['edits'].append(dict(path=path,**kw))
def node(v,path,kind='container',pos=(0,0),size=(100,100),**kw):v['nodes'].append(dict(path=path,kind=kind,pos=pos,size=size,**kw))
main=view('UISlotMachine')
for path,pos,size in [('Preview',(230,435),(570,170)),('Reel0',(40,90),(170,180)),('Reel1',(230,90),(170,180)),('Reel2',(420,90),(170,180)),('Cost',(230,-160),(570,90)),('Spin',(140,-305),(340,110)),('Bet',(420,-305),(160,110)),('Rules',(-380,620),(260,80)),('Close',(420,620),(190,80)),('Stages',(-330,-660),(285,95)),('Daily',(0,-660),(285,95)),('Rank',(330,-660),(285,95))]:edit(main,'Root/SlotPanel/'+path,pos=pos,size=size)
edit(main,'Root/SlotPanel/Result',active=False)
edit(main,'Root/SlotPanel/Spin/Text',size=(320,98))
edit(main,'Root/SlotPanel/Bet/Text',size=(140,98))
edit(main,'Root/SlotPanel/Preview/Content',cell=(150,160))
edit(main,'Root/SlotPanel/Preview/Content/Template',size=(150,160))
edit(main,'Root/SlotPanel/Preview/Content/Template/Icon',pos=(0,25),size=(90,90))
edit(main,'Root/SlotPanel/Preview/Content/Template/Name',pos=(0,-55),size=(145,50),font=24)
node(main,'Root/SlotPanel/Shop','button',(0,620),(300,80),text='Text_WonderGoddess_ShopTitle',key=True,font=30)
node(main,'Root/SlotPanel/GrandPrize',pos=(-320,135),size=(380,720),clip=True)
node(main,'Root/SlotPanel/GrandPrize/Poster','image',pos=(0,35),size=(350,622))
node(main,'Root/SlotPanel/GrandPrize/Display','hero',pos=(0,35),size=(350,622))
node(main,'Root/SlotPanel/GrandPrize/Details','button',pos=(0,-315),size=(340,75),text='Text_HeroClub_Preview',key=True,font=30)
node(main,'Root/SlotPanel/StageSummary','button',pos=(170,-490),size=(650,150),text='',font=28)
edit(main,'Root/SlotPanel/StageSummary/Text',active=False)
node(main,'Root/SlotPanel/StageSummary/Progress','text',pos=(85,35),size=(440,55),font=30,text='')
node(main,'Root/SlotPanel/StageSummary/Track','image',pos=(85,-25),size=(440,22),color=(.12,.14,.20,1))
node(main,'Root/SlotPanel/StageSummary/Track/Fill','image',size=(440,22),fill=True,color=(.32,.8,.65,1))
node(main,'Root/SlotPanel/StageSummary/Reward',pos=(-255,10),size=(120,140))
node(main,'Root/SlotPanel/StageSummary/Reward/Icon','image',pos=(0,15),size=(95,95))
node(main,'Root/SlotPanel/StageSummary/Reward/Count','text',pos=(0,-50),size=(125,40),font=24,text='')
for p in ['Daily','Stages','Shop']:node(main,'Root/SlotPanel/'+p+'/Dot','image',(110,35),(32,32),sprite=STYLE['dot'],active=False)
daily=view('UISlotMachineDaily')
for i in range(6):
 p=f'Root/DailyPanel/Row{i}'
 edit(daily,p+'/Symbol',pos=(-400,20),size=(95,95));edit(daily,p+'/Progress',pos=(-370,-55),size=(190,45),font=26);edit(daily,p+'/Rewards',active=False)
 node(daily,p+'/Track','image',pos=(-25,-64),size=(420,16),color=(.1,.14,.18,1));node(daily,p+'/Track/Fill','image',size=(420,16),fill=True,color=(.32,.8,.65,1))
 node(daily,p+'/RewardItems','grid',pos=(-30,20),size=(390,125),cell=(110,120),spacing=(8,0),constraint=2,count=1)
 node(daily,p+'/RewardItems/Template','container',size=(110,120),active=False)
 node(daily,p+'/RewardItems/Template/Icon','image',pos=(0,16),size=(85,85),raycast=True)
 node(daily,p+'/RewardItems/Template/Count','text',pos=(0,-44),size=(105,38),text='',font=24)
 node(daily,p+'/Goto','button',pos=(370,0),size=(200,90),text='Text_Mail_Go_To_Btn',key=True,font=30,active=False)
 for name,key in [('Locked','Text_ErrCodeBuildingNotUnlocked'),('Claimed','Text_Btn_claimed')]:
  node(daily,p+'/'+name,pos=(370,0),size=(200,90),active=False)
  node(daily,p+'/'+name+'/Text','text',size=(195,85),text=key,key=True,font=28)
rules=view('UISlotMachineRules')
edit(rules,'Root/RulePanel',size=(1080,1660));edit(rules,'Root/RulePanel/Bg',size=(1080,1660));edit(rules,'Root/RulePanel/Rules',pos=(0,-350),size=(980,960));edit(rules,'Root/RulePanel/Rules/Content',size=(980,2520))
node(rules,'Root/RulePanel/WildcardHint','text',pos=(0,160),size=(960,60),text='A A * : * ≠ A; AAB = ABA = BAA\nABC : A ≠ B, B ≠ C, A ≠ C',font=24)
cursor=0
for i in range(13):
 if i in [0,6,12]:
  key='Text_SlotMachine_ThreeSame' if i==0 else 'Text_SlotMachine_TwoSame' if i==6 else 'Text_SlotMachine_AllDifferent'
  node(rules,f'Root/RulePanel/Rules/Content/Group{i}','text',pos=(0,-cursor-30),size=(920,55),text=key,key=True,font=32,anchor=(.5,1));cursor+=60
 p=f'Root/RulePanel/Rules/Content/Row{i}';edit(rules,p,pos=(0,-cursor),size=(980,165));edit(rules,p+'/Bg',size=(980,165));edit(rules,p+'/Pattern',pos=(-285,48),size=(380,50),font=25);edit(rules,p+'/Reward',active=False)
 for j in range(3):
  for prefix in ['Icon','Any']:edit(rules,p+f'/{prefix}{j}',pos=(-400+j*95,-35),size=(80,80))
 edit(rules,p+'/Rate',pos=(385,0),size=(190,90),font=28)
 node(rules,p+'/RewardItems','grid',pos=(85,0),size=(330,125),cell=(100,120),spacing=(5,0),constraint=2,count=1)
 node(rules,p+'/RewardItems/Template',size=(100,120),active=False)
 node(rules,p+'/RewardItems/Template/Icon','image',pos=(0,15),size=(80,80),raycast=True)
 node(rules,p+'/RewardItems/Template/Count','text',pos=(0,-43),size=(100,38),text='',font=24)
 cursor+=180
shop=view('UISlotMachineShop','exchange')
node(shop,'Root/SlotClose','button',pos=(420,710),size=(200,85),text='Text_Btn_Idle_Return',key=True,font=30)
result=view('UISlotMachineResult','wine')
node(result,'Root/ResultMask','button',size=(1080,2600),text='',sprite='',color=(0,0,0,.78))
edit(result,'Root/ResultMask/Text',active=False)
node(result,'Root/ResultPanel',size=(980,1100))
node(result,'Root/ResultPanel/Bg','image',size=(980,1100),sprite=STYLE['board'])
node(result,'Root/ResultPanel/Title','text',pos=(-70,470),size=(650,85),text='Text_ShipEquipGainPop_Title',key=True,font=42)
node(result,'Root/ResultPanel/Close','button',pos=(370,470),size=(190,80),text='Text_Btn_Idle_Return',key=True,font=28)
node(result,'Root/ResultPanel/Multiplier','text',pos=(0,365),size=(500,70),text='',font=42)
node(result,'Root/ResultPanel/Pattern','text',pos=(0,280),size=(860,65),text='',font=32)
node(result,'Root/ResultPanel/Symbols',pos=(0,160),size=(720,160))
for i in range(3):node(result,f'Root/ResultPanel/Symbols/Icon{i}','image',pos=((i-1)*200,0),size=(135,135))
node(result,'Root/ResultPanel/Rewards','scroll',pos=(0,-210),size=(900,540),content='Root/ResultPanel/Rewards/Content')
node(result,'Root/ResultPanel/Rewards/Content','grid',size=(900,540),anchor=(.5,1),pivot=(.5,1),cell=(880,130),spacing=(0,14),constraint=1,count=1,fitY=2)
node(result,'Root/ResultPanel/Rewards/Content/Template','container',size=(880,130),active=False)
node(result,'Root/ResultPanel/Rewards/Content/Template/Icon','image',pos=(-350,0),size=(100,100),raycast=True)
node(result,'Root/ResultPanel/Rewards/Content/Template/Name','text',pos=(20,25),size=(580,60),text='',font=30)
node(result,'Root/ResultPanel/Rewards/Content/Template/Count','text',pos=(20,-35),size=(580,50),text='',font=28)
dark=(.22,.14,.07,1)
for v in views:
 for e in v['edits']:
  if '/Any' in e['path']:e['text']='*'
 for n in v['nodes']:
  if n.get('fill'):n['sprite']=STYLE['board']
  if n['kind']=='button':edit(v,n['path']+'/Text',color=dark)
  if n['kind']=='text' and ('/RewardItems/' in n['path'] or v['name']=='UISlotMachineResult' or '/StageSummary/' in n['path']):n['color']=dark
 if v['name']=='UISlotMachine':
  for name in ['Spin','Bet','Stages','Daily','Rank','Rules','Close']:edit(v,'Root/SlotPanel/'+name+'/Text',color=dark)
 if v['name']=='UISlotMachineDaily':
  for i in range(6):
   for name in ['Progress','Claim/Text','Locked/Text','Claimed/Text']:edit(v,f'Root/DailyPanel/Row{i}/'+name,color=dark)
 if v['name']=='UISlotMachineRules':
  for i in range(13):
   for name in ['Pattern','Rate','Any0','Any1','Any2']:edit(v,f'Root/RulePanel/Rules/Content/Row{i}/'+name,color=dark)
spec=dict(version=1,styles=STYLE,views=views)
(ROOT/'layout_spec.json').write_text(json.dumps(spec,ensure_ascii=False,indent=2),encoding='utf-8')
print('LAYOUT_SPEC_VIEWS',len(views),'NODES',sum(len(v['nodes']) for v in views))
