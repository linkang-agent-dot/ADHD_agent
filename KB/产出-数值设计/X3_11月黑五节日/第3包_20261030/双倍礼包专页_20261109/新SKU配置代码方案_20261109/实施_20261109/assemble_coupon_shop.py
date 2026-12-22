"""Clone inspected native UI documents. No Editor/main-workspace/index writes."""
from pathlib import Path
from collections import OrderedDict
import re,json,subprocess,hashlib,shutil,uuid

root=Path(r'C:\x3p-wt-bf-coupon-3740-df-20261109')
base=root/'client/Assets/Res/UI/Prefab'
out=Path(__file__).parent
old=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\第3包_20261030\tools\assemble_slot_prefabs_offline.py').read_text(encoding='utf-8')
n={}
exec('from collections import OrderedDict\nimport re,json\n'+old[old.index('def field('):old.index('old={name:')],n)
Prefab=n['Prefab'];vec=n['vec']
def load(rel):return Prefab((base/rel).read_text(encoding='utf-8'))
def normalize_title_gradient(p):
    # UIActvTaskTemplate carries an orphaned legacy gradient script. New shop
    # uses the current UIGradient contract verified in UIMechaDungeonGetCard.
    for ident,(kind,body) in list(p.docs.items()):
        if '45facfdc6a639f041b007c036dc527b8' not in body:continue
        fields='''  m_Script: {fileID: 11500000, guid: 3fb48d82dc0e94a2b9246d17d04f8748, type: 3}
  m_Name:
  m_EditorClassIdentifier:
  m_Direction: 1
  m_Color1: {r: 1, g: 0.93105453, b: 0.5424528, a: 1}
  m_Color2: {r: 1, g: 0.67956156, b: 0.0990566, a: 1}
  m_Color3: {r: 1, g: 1, b: 1, a: 1}
  m_Color4: {r: 1, g: 1, b: 1, a: 1}
  m_Rotation: 0
  m_Offset1: 0
  m_Offset2: 0
  m_GradientStyle: 1
  m_ColorSpace: -1
  m_IgnoreAspectRatio: 1
'''
        p.docs[ident]=(kind,body.split('  m_Script:',1)[0]+fields)
def clone_all(p,src,parent,name):
    mapping={i:p.alloc() for i in src.docs}
    for old,(kind,body) in src.docs.items():
        body=re.sub(r'\{fileID: (-?\d+)(,\s*guid:[^}]*)?\}',lambda m:m[0] if m[2] else '{fileID: '+mapping.get(m[1],'0')+'}',body)
        p.docs[mapping[old]]=(kind,body)
        if old in src.stripped:p.stripped.add(mapping[old])
    p.refresh();g=mapping[src.root];p.set(g,'m_Name',name);p.refresh();p.attach(g,parent);return g
def remove_component(p,g,i):
    b=p.body(g);b=re.sub(r'^  - component: \{fileID: '+re.escape(i)+r'\}\n','',b,flags=re.M);p.docs[g]=('1',b);p.docs.pop(i);p.refresh()
def clean_container(p,src,path,parent,name):
    g=p.clone(src,path,parent,name,False)
    for c in list(p.components[g]):
        if p.docs[c][0] not in ['224','4']:remove_component(p,g,c)
    return g
task=load('Activity/UIActvTaskTemplate.prefab');row=load('Activity/ActvTaskTemplate.prefab')
price=load('Button/UIBtnPurchase.prefab');confirm=load('Map/UIConfirmPopup.prefab');main=load('Activity/UIActvMainPanel.prefab')
def guid(rel):
    text=subprocess.check_output(['git','show','HEAD:client/Assets/Res/UI/'+rel],cwd=root,text=True)
    return re.search(r'^guid: (.+)$',text,re.M)[1]
circle=guid('Spirits/Common/Icon_circle.png.meta')
arrow=guid('NewSprite/Common/WhiteImg/Common_WhiteImg_Arrow2.png.meta')
coupon_guid='ed9cb5b075874740a3128d3740000200'
source_icon='UIBtnCurrency/Integral/Txt/Icon900'
def image(p,parent,name,pos,size,sprite='',color=(1,1,1,1)):
    g=p.clone(price,source_icon,parent,name,False);p.rect(g,dict(pos=pos,size=size),True)
    p.image(g,dict(sprite=sprite,color=color,raycast=False))
    i=p.component(g,'m_Sprite:');p.set(i,'m_Type',0)
    return g
def text(p,parent,name,pos,size,value='',font=30,color=(.25,.15,.06,1)):
    g=p.clone(row,'text_count',parent,name,False);p.rect(g,dict(pos=pos,size=size),True)
    p.text(g,dict(text=value,key=value.startswith('TXT_'),font=font,color=color))
    return g
def container(p,parent,name,pos=(0,0),size=(0,0)):
    g=clean_container(p,task,'Root/Animation/Top',parent,name);p.rect(g,dict(pos=pos,size=size),True);return g
def button(p,parent,name,pos,size,label):
    g=p.clone(row,'btn_Claim',parent,name,True);p.rect(g,dict(pos=pos,size=size),True)
    p.set(g,'m_IsActive',1)
    full=next(k for k,v in p.paths.items() if v==g).split('/',1)[1]
    p.rect(p.go(full+'/txt'),dict(pos=[0,0],size=[size[0]-12,size[1]-8]),True)
    p.text(p.go(full+'/txt'),dict(text=label,key=label.startswith('TXT_'),font=30,color=[1,1,1,1]))
    return g

p=Prefab((base/'Activity/UIActvTaskTemplate.prefab').read_text(encoding='utf-8'));p.rename('UIActvGiftCouponShop')
normalize_title_gradient(p)
for path in ['Root/Role','Root/Animation/Top/UIBtnGift','Root/Animation/Top/UIBtnProperty','Root/Animation/Top/UIPrivilege','Root/Animation/Top/DailyGift']:
    if p.rootname+'/'+path in p.paths:p.set(p.go(path),'m_IsActive',0)
anim=p.go('Root/Animation');top=p.go('Root/Animation/Top')
banner=image(p,top,'CouponBanner',[265,-100],[430,295],coupon_guid)
p.rect(p.go('Root/Animation/Top/txt_title'),dict(pos=[25,-95],size=[610,90]))
p.text(p.go('Root/Animation/Top/txt_title'),dict(text='TXT_GiftCoupon_ShopTitle_3740',key=True,font=64))
p.rect(p.go('Root/Animation/Top/txt_desc'),dict(pos=[30,-310],size=[650,70]))
p.text(p.go('Root/Animation/Top/txt_desc'),dict(text='TXT_GiftCoupon_ShopDesc_3740',key=True,font=30))
text(p,anim,'CouponCount',[405,-55],[160,60],'×0',38,[1,1,1,1])
image(p,anim,'CouponBalanceIcon',[285,-55],[90,62],coupon_guid)
cats=container(p,anim,'Categories',[0,-545],[1050,90]);p.rect(cats,dict(anchor=[.5,1]))
for category,label in enumerate(['TXT_GiftCoupon_CategoryRecommended_3740','TXT_GiftCoupon_CategoryHero_3740','TXT_GiftCoupon_CategoryShip_3740'],1):
    tab=p.clone(main,'Panel/TitleList/View/TabItem',cats,'Tab'+str(category),True)
    p.set(tab,'m_IsActive',1)
    p.rect(tab,dict(pos=[(category-2)*350,0],size=[345,88]),True)
    # Native TabUnit is not used by this three-category controller.
    for c in list(p.components[tab]):
        if p.docs[c][0]=='114' and 'e8dabf9c20c3a9d47a4f66b76d2e159d' in p.body(c):
            p.set(c,'m_Enabled',0)
    for state in ['On','Off']:
        full='Root/Animation/Categories/Tab'+str(category)+'/'+state
        p.rect(p.go(full),dict(pos=[0,0],size=[345,88]),True)
        p.rect(p.go(full+'/Text'),dict(pos=[0,0],size=[320,70]),True)
        p.text(p.go(full+'/Text'),dict(text=label,key=True,font=38,color=[1,.9,.65,1]))
        for name in ['icon']:
            if p.rootname+'/'+full+'/'+name in p.paths:p.set(p.go(full+'/'+name),'m_IsActive',0)
    red='Root/Animation/Categories/Tab'+str(category)+'/Red'
    if p.rootname+'/'+red in p.paths:p.set(p.go(red),'m_IsActive',0)

page=p.go('Root/Animation/Page');p.rect(page,dict(pos=[0,-210],size=[1050,-850]))
scroll=p.go('Root/Animation/Page/List');content=p.go('Root/Animation/Page/List/View/Content');viewport=p.go('Root/Animation/Page/List/View')
oldscroll=p.component(scroll,'m_ScrollSensitivity:');remove_component(p,scroll,oldscroll)
scrollsrc=confirm.component(confirm.go('Root/Scroll View'),'m_ScrollSensitivity:')
newscroll=p.add_component(scroll,confirm,scrollsrc)
for key,value in [('m_Content','{fileID: '+p.gotrans[content]+'}'),('m_Viewport','{fileID: '+p.gotrans[viewport]+'}'),('m_Horizontal',0),('m_Vertical',1),('m_Enabled',1)]:p.set(newscroll,key,value)
for c in p.components[content]:
    if 'm_Spacing:' in p.body(c):p.set(c,'m_Spacing',12)
    if 'prefabsBar:' in p.body(c):p.set(c,'m_Enabled',0)

for family in range(1,11):
    card=container(p,content,'Card'+str(family),size=[1030,280])
    bg=p.clone(row,'bg',card,'Background',True);p.rect(bg,dict(pos=[0,0],size=[1030,280]),True)
    text(p,card,'Title',[-460,93],[530,70],'',40);p.set(p.gotrans[p.go('Root/Animation/Page/List/View/Content/Card'+str(family)+'/Title')],'m_Pivot',vec([0,.5]))
    text(p,card,'Limit',[100,95],[250,60],'TXT_GiftCoupon_PeriodLimit_3740',27)
    rewards=container(p,card,'Rewards',[-190,-35],[610,135])
    # Horizontal native LayoutGroup lays out core and smaller unchanged slots.
    layoutsrc=next(c for c in main.components[main.go('Panel/TitleList/View/Content')] if 'm_Spacing:' in main.body(c))
    layout=p.add_component(rewards,main,layoutsrc)
    for key,value in [('m_Spacing',8),('m_ChildAlignment',3),('m_ChildForceExpandWidth',0),('m_ChildForceExpandHeight',0),('m_ChildControlWidth',0),('m_ChildControlHeight',0)]:
        if re.search(r'^  '+key+':',p.body(layout),re.M):p.set(layout,key,value)
    for i in range(8):
        slot=container(p,rewards,'Slot'+str(i),size=[120,120])
        image(p,slot,'Quality',[0,0],[120,120])
        image(p,slot,'Icon',[0,0],[105,105])
        text(p,slot,'Count',[0,-40],[120,40],'',26,[1,1,1,1])
        badge=container(p,slot,'Double',[42,43],[50,32]);image(p,badge,'Bg',[0,0],[50,32],color=[.85,.12,.04,1]);text(p,badge,'Txt',[0,0],[50,32],'×2',25,[1,1,1,1])
    buy=clone_all(p,price,card,'Purchase');p.rect(buy,dict(pos=[335,4],size=[280,105]),True)
    # The stock integral display is replaced by its read-only PackPrice.Points line.
    integral='Root/Animation/Page/List/View/Content/Card'+str(family)+'/Purchase/UIBtnCurrency/Integral'
    p.set(p.go(integral),'m_IsActive',0)
    for name,x,flip in [('Left',160,True),('Right',495,False)]:
        ar=image(p,card,name,[x,5],[36,70],arrow,[1,.8,.3,1]);p.image(ar,dict(raycast=True));p.set(p.gotrans[ar],'m_LocalScale',vec([-1 if flip else 1,1,1]))
        for source_component in row.components[row.go('btn_Claim')]:
            if any(g in row.body(source_component) for g in ['1da2a900e79078449848779d2f553a64','5e2aea1dd1bda784e98010997c09baef']):p.add_component(ar,row,source_component)
    points=container(p,card,'Points',[335,-74],[260,46]);image(p,points,'Icon',[-50,0],[32,32])
    # Native point icon source preserved.
    pointsicon=p.go('Root/Animation/Page/List/View/Content/Card'+str(family)+'/Points/Icon')
    p.set(p.component(pointsicon,'m_Sprite:'),'m_Sprite',re.search(r'^  m_Sprite: (.+)$',price.body(price.component(price.go(source_icon),'m_Sprite:')),re.M)[1])
    text(p,points,'Count',[20,0],[150,44],'0',28)
    image(p,card,'Coupon',[450,-35],[80,56],coupon_guid)
    dots=container(p,card,'Dots',[335,-113],[230,25])
    for d in range(5):image(p,dots,'Dot'+str(d),[(d-2)*32,0],[18,18],circle,[1,.65,.05,1])
    hi=image(p,card,'Highlight',[0,0],[1030,280],color=[1,.7,.1,.12]);p.set(hi,'m_IsActive',0)
    viewed=text(p,card,'Viewed',[340,112],[270,42],'TXT_GiftCoupon_ViewedPack_3740',25);p.set(viewed,'m_IsActive',0)

target=base/'Activity/UIActvGiftCouponShop.prefab';p.save(target)
target.with_suffix('.prefab.meta').write_text('fileFormatVersion: 2\nguid: 37400020df114c14a5bd52f39e941c00\nPrefabImporter:\n  externalObjects: {}\n',encoding='utf-8')
guide=Prefab((base/'Map/UIConfirmPopup.prefab').read_text(encoding='utf-8'));guide.rename('UIGiftCouponGuide')
guide.set(guide.go('Root/Btns'),'m_IsActive',0);guide.set(guide.go('Root/Toggle'),'m_IsActive',0)
guide.set(guide.gotrans[guide.go('Root/Scroll View/Viewport/Content')],'m_Pivot',vec([.5,1]))
button(guide,guide.go('Root'),'DoubleBuy',[-190,-170],[330,100],'TXT_GiftCoupon_DoubleBuy_3740')
button(guide,guide.go('Root'),'OriginalBuy',[190,-170],[330,100],'TXT_GiftCoupon_OriginalBuy_3740')
guide.text(guide.go('Root/Title'),dict(text='TXT_GiftCoupon_GuideTitle_3740',key=True,font=42))
guide.text(guide.go('Root/Scroll View/Viewport/Content/Desc'),dict(text='TXT_GiftCoupon_GuideDesc_3740',key=True,font=32))
target2=base/'Activity/UIGiftCouponGuide.prefab';guide.save(target2)
target2.with_suffix('.prefab.meta').write_text('fileFormatVersion: 2\nguid: 37400030df114c14a5bd52f39e941c00\nPrefabImporter:\n  externalObjects: {}\n',encoding='utf-8')
result=dict(shop_nodes=len(p.paths),guide_nodes=len(guide.paths),files={str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in [target,target2]},runtime_passed=False)
(out/'prefab_assembly.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
