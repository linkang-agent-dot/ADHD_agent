"""Regatta native-component mockups v1. Offline artifact builder; no game writes.

Run with --assets-only to inspect the verified sprite set before composing pages.
"""
from pathlib import Path
import argparse
import base64
import hashlib
import html
import json
import sys
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools')
from x3_sprite_compositor import AssetLibrary,text,nine_slice,digest

ROOT=Path(__file__).parent
CASE=ROOT.parent
OUT=ROOT/'optimized-v1'
PROJECT=Path('C:/x3-project/client')
AUDIT=CASE/'原生化排查_20261114/all-prefab-audit.json'
LIB=AssetLibrary(AUDIT,PROJECT,OUT)
LIB.rows += json.loads((OUT/'native-item-audit.json').read_text(encoding='utf-8-sig'))
ALIASES=[
 ('panel','UIConfirmPopup','/Root/BG'),
 ('title','UIConfirmPopup','/Root/BG/BG'),
 ('row','UIRankTemplate','/Bg'),
 ('row_now','UIRankAwardTemplate','/BgNow'),
 ('blue','UIBtnPriceBlue','UIBtnPriceBlue'),
 ('green','UIBtnPriceGreen','UIBtnPriceGreen'),
 ('gold','UIActvACLeague','/Bottom/BtnBlue'),
 ('orange','UIVipLevelUp','/Root/BtnClose'),
 ('close','UIRankReward','/Root/Animation/Top/btn_close/bg'),
 ('return','BottomPublicTabList','/Return/Img'),
 ('bottom','BottomPublicTabList','/Bk'),
 ('tab_off','BottomPublicTabList','/Normal/Common_btn_PageTab2_Normal'),
 ('tab_on','BottomPublicTabList','/Press/Common_btn_PageTab2_Press'),
 ('sub_off','UIRankReward','/Tabs/tabs/Daily/Normal/bg'),
 ('sub_on','UIRankReward','/Tabs/tabs/Daily/Select/bg'),
 ('card_basic','UIActvLoginChoice','/Packs/ColBasic/Panel'),
 ('card_gold','UIActvLoginChoice','/Packs/ColLuxury/Panel'),
 ('ribbon','UIActvLoginChoice','/Packs/ColLuxury/ribbon_tagline'),
 ('vip_bg','UIVipLevelUp','/Root/Content/BG'),
 ('vip_line','UIVipLevelUp','/Root/Content/Line'),
 ('rank1','UIRankAwardTemplate','/Rank/Rank1/icon'),
 ('rank2','UIRankAwardTemplate','/Rank/Rank2/icon'),
 ('rank3','UIRankAwardTemplate','/Rank/Rank3/icon'),
 ('pass_free','UIActvBattlePass','/Content/Title/Free/Bg'),
 ('pass_paid','UIActvBattlePass','/Content/Title/Pack/Bg'),
 ('lock','BattlePassRwdItem','/Lock/Img'),
 ('check','BattlePassRwdItem','/Receive/Img'),
 ('info','UIRank','/Root/btn_info/bg'),
]
ALIASES += [('nav_'+name.lower(),'UIActvGuildRegatta','/Root/TabBar/Tab_'+name+'/Img') for name in ('Race','Task','Reward','Rank','Fleet','Merit')]
ALIASES += [('league'+str(i),'UIActvGuildRegatta','/Root/BtnLeague/MedalLib/L'+str(i)) for i in range(1,6)]
ALIASES += [('merit'+str(i),'UIActvGuildRegattaMeritUp','/Root/BadgeLib/B'+str(i)) for i in range(1,6)]
ALIASES += [('item_'+name,'UIActvGuildRegattaBoard','/Root/IconLib/'+name) for name in ('daily','speed','rose','gem','wood','wine','wine2','gold','silver','tavern','arena','book','beast','card','equip','hammer')]
ALIASES += [('item_'+name,'UIActvGuildRegattaBoard','/Root/IconLib/'+name) for name in ('it1008','it1002','it1022','it7001','it7002')]
ALIASES += [
 ('merit_coin','UIActvGuildRegattaBoard','/Root/Tile/Img_Caption/Pts/Img_Coin'),
 ('plus','UIActvGuildRegattaBoard','/Root/Img_ChanceBg/BtnBuy'),
 ('glow','UIActvGuildRegattaMeritUp','/Root/Img_Glow'),
 ('scene','UIActvGuildRegattaFleet','/Root/ShipCard/Img_Scene'),
 ('ship3','UIActvGuildRegattaFleet','/Root/StageLib/P3'),
 ('flagbg','UIActvGuildRegattaSeasonMerit','/Root/Card/Img_CrestBg'),
 ('flagicon','UIActvGuildRegattaSeasonMerit','/Root/Card/Img_CrestSymbol'),
 ('shop_art','UIActvGuildRegattaPassShop','/Root/Img_Bg'),
 ('sea','UIActvGuildRegatta','/Root/bg'),
 ('ticket_main','UIActvGuildRegattaJoin','/Root/Img_Main'),
 ('ticket_stub','UIActvGuildRegattaJoin','/Root/Img_Stub'),
]
PROOF=json.loads((ROOT/'image-provenance.json').read_text(encoding='utf-8'))
PAIRS={r['id']:r for r in PROOF}
ORIGINAL={r['id']:Image.open(r['left']['image_path']).convert('RGBA').resize((1080,1920),Image.Resampling.LANCZOS) for r in PROOF}
PAGE=''
REGIONS=[]


def sprite(canvas,alias,box,fit='slice'):
    LIB.sprite(canvas,alias,box,fit,page=PAGE)


def crop_copy(canvas,source,box,dest=None,kind='retained historical screenshot content'):
    x,y,w,h=map(round,box)
    cut=source.crop((x,y,x+w,y+h))
    dx,dy=(x,y) if dest is None else dest
    canvas.alpha_composite(cut,(round(dx),round(dy)))
    REGIONS.append({'page':PAGE,'source_box':list(box),'dest':[dx,dy],'kind':kind})


def button(canvas,box,label,skin='gold',size=34):
    sprite(canvas,skin,box)
    x,y,w,h=box
    color='#fff5d7' if skin in ('blue','green','orange') else '#503515'
    text(canvas,(x+w/2,y+h/2),label,size,color,anchor='mm',width=w-35,stroke=1 if skin in ('blue','green','orange') else 0)


def title(canvas,label,y=95,width=690,close=False):
    sprite(canvas,'title',((1080-width)/2,y,width,92),'stretch')
    text(canvas,(540,y+42),label,43,'#ffeaa2',anchor='mm',width=width-100,stroke=2)
    if close:sprite(canvas,'close',(926,y+3,96,96),'contain')


def footer(canvas,selected='Race'):
    sprite(canvas,'bottom',(0,1745,1080,175),'stretch')
    sprite(canvas,'return',(12,1790,126,93),'contain')
    for i,(key,label) in enumerate(zip(('Race','Task','Reward','Rank','Fleet','Merit'),('远航赛','任务','奖励','排名','船队','功勋'))):
        x=140+i*155
        sprite(canvas,'tab_on' if key==selected else 'tab_off',(x,1767,154,142),'slice')
        sprite(canvas,'nav_'+key.lower(),(x+40,1779,73,73),'contain')
        text(canvas,(x+77,1877),label,27,'#fff1ba' if key==selected else '#eadab2',anchor='mm',width=145,stroke=1)


def paper_page(key,label,selected):
    canvas=ORIGINAL[key].copy()
    sprite(canvas,'panel',(0,78,1080,1685))
    title(canvas,label)
    footer(canvas,selected)
    return canvas


def modal(key,label,box=(45,235,990,1430)):
    canvas=main_page()
    canvas.alpha_composite(Image.new('RGBA',canvas.size,(0,0,0,160)))
    x,y,w,h=box
    sprite(canvas,'panel',box)
    sprite(canvas,'title',(x+w*.16,y+5,w*.68,90),'stretch')
    text(canvas,(x+w/2,y+48),label,42,'#ffeaa2',anchor='mm',width=w*.58,stroke=2)
    sprite(canvas,'close',(x+w-102,y+12,94,94),'contain')
    return canvas


def tab_pair(canvas,y,left,right,selected=0,x=170,w=740):
    for i,label in enumerate((left,right)):
        xx=x+i*(w/2+6)
        sprite(canvas,'sub_on' if i==selected else 'sub_off',(xx,y,w/2-6,78))
        text(canvas,(xx+(w/2-6)/2,y+35),label,32,'#694721',anchor='mm',width=w/2-35)


def item(canvas,alias,x,y,size=130,quantity=None,quality=4,locked=False,got=False):
    sprite(canvas,'quality'+str(quality),(x,y,size,size),'stretch')
    sprite(canvas,'item_'+alias,(x+size*.09,y+size*.07,size*.82,size*.82),'contain')
    if quantity is not None:text(canvas,(x+size-8,y+size-5),str(quantity),27,'#fff7dc',anchor='rs',width=size-15,stroke=2)
    if locked:sprite(canvas,'lock',(x-6,y-5,size*.34,size*.4),'contain')
    if got:sprite(canvas,'check',(x+size*.68,y-8,size*.4,size*.4),'contain')


def main_page():
    canvas=ORIGINAL['V01'].copy()
    # Gameplay lanes are pixel-identical; only the existing UI overlay bands change.
    sea=LIB.image('sea').resize((1080,1920),Image.Resampling.LANCZOS)
    canvas.alpha_composite(sea.crop((0,90,1080,345)),(0,90))
    LIB.uses.append({'page':PAGE,'alias':'sea','box':[0,90,1080,255],'fit':'restore original sea artwork under removed ribbon'})
    sprite(canvas,'panel',(80,100,920,240))
    sprite(canvas,'title',(300,169,600,92),'stretch')
    sprite(canvas,'league4',(128,121,146,180),'contain')
    text(canvas,(600,211),'史诗联赛',40,'#ffe8a4',anchor='mm',stroke=2)
    button(canvas,(290,1650,500,100),'去做任务','gold',40)
    footer(canvas,'Race')
    return canvas


def board_page():
    c=paper_page('V02','任务','Task')
    sprite(c,'row',(160,225,760,90));text(c,(520,267),'参赛次数：6 / 20',34,anchor='mm');sprite(c,'plus',(825,235,64,64),'contain')
    text(c,(100,355),'个人任务',38);text(c,(950,355),'刷新剩余 13',28,anchor='ra')
    data=[('daily',108,3),('speed',81,3)]
    for i,(ico,pts,q) in enumerate(data):
        x=105+i*286;item(c,ico,x,410,228,quality=q)
        sprite(c,'merit_coin',(x+34,652,36,36),'contain');text(c,(x+79,672),'+'+str(pts),29,anchor='lm')
    sprite(c,'row',(685,410,285,285));text(c,(827,448),'任务详情',31,anchor='mm')
    text(c,(827,505),'功勋 +81',29,anchor='mm');button(c,(710,580,235,78),'接取','green',31)
    text(c,(100,737),'公会任务',38);text(c,(950,737),'刷新剩余 60',28,anchor='ra')
    tiles=[('gold',450,5),('silver',108,3),('speed',81,3),('beast',108,4),('book',108,4),('gem',108,4),('arena',108,3),('wood',81,3),('tavern',108,4)]
    for i,(ico,pts,q) in enumerate(tiles):
        x=100+(i%3)*298;y=803+(i//3)*284
        item(c,ico,x,y,230,quality=q)
        sprite(c,'merit_coin',(x+27,y+240,34,34),'contain');text(c,(x+72,y+257),'+'+str(pts),28,anchor='lm')
    return c


def fleet_page():
    c=paper_page('V03','船队','Fleet')
    # Preserve the complete ship/sea presentation, excluding the old external blue frame.
    sprite(c,'scene',(140,205,800,280),'stretch')
    sprite(c,'ship3',(340,205,400,268),'contain')
    sprite(c,'row',(95,505,890,134));text(c,(125,535),'船队等级  Lv.3',31)
    text(c,(125,593),'全会任务积分 +15%  ·  每人刷新 +3',29)
    text(c,(540,682),'船长通行证专属',33,anchor='mm')
    sprite(c,'row',(95,715,890,164))
    for i,(ico,label) in enumerate((('nav_fleet','船只升级'),('nav_merit','船长标识'),('nav_rank','船长头像框'),('nav_reward','船长铭牌'))):
        sprite(c,ico,(150+i*212,735,70,70),'contain');text(c,(185+i*212,836),label,25,anchor='mm',width=190)
    text(c,(115,930),'当前功勋：1,561',35)
    button(c,(725,905,240,74),'一键领取','green',30)
    for i,label in enumerate(('免费','远航通行证','船长通行证')):
        sprite(c,'pass_free' if i==0 else 'pass_paid',(235+i*242,1014,232,72),'stretch');text(c,(351+i*242,1047),label,27,'#593d24',anchor='mm',width=215)
    rows=[(100,('it1008','speed','wine'),('8,000','1','2')),(250,('it1008','wine','speed'),('8,000','2','2')),(400,('gem','wine','gold'),('300','5','60'))]
    for ri,(need,icons,nums) in enumerate(rows):
        y=1106+ri*168
        sprite(c,'row',(90,y,900,156));text(c,(150,y+62),str(need),27,anchor='mm')
        for col,(ico,num) in enumerate(zip(icons,nums)):item(c,ico,260+col*242,y+13,127,num,4,got=True)
    button(c,(260,1635,560,84),'解锁通行证','gold',35)
    return c


def rewards_page():
    c=paper_page('V04','奖励','Reward')
    tab_pair(c,225,'公会奖励','个人奖励')
    text(c,(540,350),'公会积分 15,061  ·  个人功勋 1,561',32,anchor='mm')
    data=[(2500,0,'it1008','18,000',True),(6000,0,'it1008','21,000',True),(10000,175,'wine','1',True),(14000,175,'rose','1',True),(19000,350,'it1008','29,000',False),(24000,350,'it1008','20,000',False)]
    for i,(score,need,ico,qty,got) in enumerate(data):
        y=414+i*197
        sprite(c,'row',(90,y,900,177));text(c,(120,y+47),'公会积分 '+f'{score:,}',34)
        if need:text(c,(120,y+111),'需个人功勋 '+str(need),28)
        item(c,ico,613,y+20,130,qty,4)
        if got:sprite(c,'check',(874,y+59,72,72),'contain')
        else:text(c,(876,y+87),'未达成',30,anchor='mm')
    button(c,(290,1630,500,88),'一键领取','green',37)
    return c


def ranking_page():
    c=paper_page('V05','排名','Rank')
    sprite(c,'info',(927,108,70,70),'contain')
    tab_pair(c,225,'公会排名','个人排名',1)
    # Same podium arrangement (2/1/3), native row/card surfaces and badges.
    boxes=[(1,400,475,280,570),(2,80,565,280,480),(3,720,565,280,480)]
    for rank,x,y,w,h in boxes:
        sprite(c,'row_now' if rank==1 else 'row',(x,y,w,h))
        sprite(c,'rank'+str(rank),(x+w/2-65,y-96,130,148),'contain')
        sx,sy={1:(477,402),2:(136,441),3:(819,448)}[rank]
        # Actual avatar pixels from the same screenshot; circular clipping removes old card backdrop.
        cut=ORIGINAL['V05'].crop((sx,sy,sx+126,sy+126)).resize((148,148),Image.Resampling.LANCZOS);mask=Image.new('L',(148,148));ImageDraw.Draw(mask).ellipse((0,0,147,147),fill=255);cut.putalpha(mask);c.alpha_composite(cut,(x+66,y+108))
        text(c,(x+w/2,y+45),'Player30978' if rank==2 else ('本组船长' if rank==1 else '船长'),24,anchor='mm',width=w-20)
        score={1:'1,500',2:'600',3:'50'}[rank]
        sprite(c,'merit_coin',(x+w/2-75,y+h-113,45,45),'contain');text(c,(x+w/2+25,y+h-90),score,38,anchor='mm')
        sprite(c,'merit'+str({1:4,2:2,3:1}[rank]),(x+w-70,y+230,55,78),'contain')
    sprite(c,'row_now',(90,1450,900,100));text(c,(540,1500),'我 · 熟练水手 · 第2名 · 功勋 600',33,anchor='mm')
    button(c,(330,1610,420,90),'名次奖励','blue',37)
    return c


def merit_page():
    c=paper_page('V06','功勋','Merit')
    sprite(c,'row_now',(90,230,900,235));sprite(c,'merit2',(120,245,150,190),'contain')
    text(c,(310,272),'熟练水手',37);text(c,(310,337),'本期个人功勋：1,561',31);text(c,(310,399),'距「大副」还差 739',29)
    names=('见习水手','熟练水手','大副','航海长','传奇船长');scores=(400,1150,2300,3400,4450)
    for i,(name,need) in enumerate(zip(names,scores)):
        y=520+i*196;sprite(c,'row_now' if i==1 else 'row',(90,y,900,177));sprite(c,'merit'+str(i+1),(124,y+12,120,152),'contain')
        text(c,(290,y+47),name,35);text(c,(290,y+110),'个人功勋达 '+f'{need:,}',29)
        if i==0:sprite(c,'check',(865,y+60,70,70),'contain')
        else:text(c,(875,y+86),'当前军衔' if i==1 else '未达成',29,anchor='mm')
    button(c,(310,1585,460,90),'查看个人功勋榜','blue',34)
    return c


def join_page():
    c=main_page();c.alpha_composite(Image.new('RGBA',c.size,(0,0,0,200)))
    for alias,box in [('ticket_main',(84,261,911,1082)),('ticket_stub',(84,1348,911,313))]:
        x,y,w,h=box
        retained=ORIGINAL['V07'].crop((x,y,x+w,y+h))
        retained.putalpha(LIB.image(alias).resize((w,h),Image.Resampling.LANCZOS).getchannel('A'))
        c.alpha_composite(retained,(x,y))
        REGIONS.append({'page':PAGE,'source_box':list(box),'kind':'original ticket pixels clipped by original ticket sprite alpha'})
    crop_copy(c,ORIGINAL['V07'],(116,1330,847,55),kind='original ticket perforation')
    # Ticket body, compass, scene illustration, perforation and stub stay original pixels.
    paper=LIB.image('ticket_main').crop((110,500,725,630)).resize((820,136),Image.Resampling.LANCZOS)
    c.alpha_composite(paper,(130,466))
    sprite(c,'title',(122,489,836,100),'stretch');text(c,(540,536),'公会远航赛',43,'#ffeaa2',anchor='mm',stroke=2)
    sprite(c,'close',(940,275,94,94),'contain')
    button(c,(350,1452,380,86),'撕票登船','gold',34)
    return c


def league_page():
    c=modal('V08','段位介绍',(45,247,990,1450))
    text(c,(540,396),'每期按组内名次与积分结算升降段',31,anchor='mm',width=860)
    names=('传说联赛','史诗联赛','黄金联赛','白银联赛','青铜联赛')
    up=('已是最高段位','组内前2名且积分 ≥ 75,000 升段','组内前2名且积分 ≥ 65,000 升段','组内前4名且积分 ≥ 55,000 升段','积分达40,000直接升段')
    down=('组内后2名且积分 ≤ 30,000 降段','组内后2名且积分 ≤ 25,000 降段','组内后4名且积分 ≤ 20,000 降段','组内后4名且积分 ≤ 15,000 降段','不降段')
    for i in range(5):
        y=464+i*208;sprite(c,'row_now' if i==1 else 'row',(90,y,900,190));sprite(c,'league'+str(5-i),(115,y+25,128,140),'contain')
        text(c,(273,y+28),names[i],34);text(c,(273,y+82),up[i],28,width=660);text(c,(273,y+125),down[i],28,width=660)
        if i==1:text(c,(911,y+32),'本期',26,anchor='ra')
    text(c,(540,1580),'本组参赛公会不足6家时，本期不开升降段',27,anchor='mm',width=860)
    return c


def shop_page():
    c=modal('V09','远航通行证',(30,120,1020,1680))
    # Preserve the harbor/ghost-ship illustration pixels, removing only the surrounding UI ornament.
    art=LIB.image('shop_art').crop((65,180,860,670)).resize((860,530),Image.Resampling.LANCZOS)
    c.alpha_composite(art,(110,290))
    LIB.uses.append({'page':PAGE,'alias':'shop_art','source_crop':[65,180,860,670],'box':[110,290,860,530],'fit':'crop+resize'})
    text(c,(540,884),'解锁更多远航奖励，成为船长助力全会',34,anchor='mm',width=900)
    sprite(c,'card_basic',(80,965,440,680),'stretch');sprite(c,'card_gold',(565,940,430,715),'stretch')
    text(c,(300,1028),'远航通行证',35,'#ffedbd',anchor='mm',width=350,stroke=1);text(c,(780,1100),'船长通行证',35,anchor='mm',width=320)
    text(c,(300,1105),'解锁远航档全部奖励',28,anchor='mm',width=350)
    text(c,(780,1150),'包含远航通行证全部内容',26,anchor='mm',width=340)
    text(c,(780,1200),'助力船只 · 船长标识',27,anchor='mm',width=330)
    text(c,(780,1245),'头像框与铭牌（限时）',27,anchor='mm',width=330)
    rewards=('book','wood','wine','gem','speed','gold')
    for col,cx in enumerate((120,600)):
        text(c,(cx+160,1288),'可获得奖励',29,anchor='mm')
        for j,ico in enumerate(rewards):item(c,ico,cx+(j%3)*112,1320+(j//3)*120,100,quality=4)
    button(c,(142,1575,310,86),'已包含','blue',33);button(c,(620,1575,310,86),'已拥有','gold',33)
    text(c,(540,1725),'已购远航通行证仍可升级为船长通行证',29,anchor='mm',width=880)
    return c


def rank_rewards_page():
    c=modal('V10','名次奖励',(45,245,990,1460))
    for i in range(5):
        x=100+i*178;sprite(c,'sub_on' if i==2 else 'sub_off',(x,385,166,141));sprite(c,'league'+str(i+1),(x+40,389,85,92),'contain');text(c,(x+83,497),('青铜','白银','黄金','史诗','传说')[i],25,anchor='mm')
    tab_pair(c,556,'公会排名','个人排名',x=170,w=740)
    text(c,(540,685),'活动结束按组内名次发给本会参赛成员',27,anchor='mm',width=870)
    for i in range(5):
        y=743+i*160;sprite(c,'row',(90,y,900,146))
        if i<3:sprite(c,'rank'+str(i+1),(105,y+8,112,127),'contain')
        else:text(c,(165,y+73),'4~6' if i==3 else '7~12',33,anchor='mm')
        item(c,'gold',340,y+15,116,'2' if i<2 else '1',4)
        if i<2:item(c,'wine' if i==0 else 'speed',510,y+15,116,'1',4)
    sprite(c,'row_now',(100,1570,880,86));text(c,(540,1613),'我的公会：史诗联赛 · 当前组内第1名',29,anchor='mm',width=830)
    return c


def merit_up_page():
    c=merit_page()
    c.alpha_composite(Image.new('RGBA',c.size,(0,0,0,185)))
    # A current VIP upgrade background/line, rather than an unrelated confirmation panel.
    sprite(c,'panel',(160,420,760,1100));sprite(c,'vip_bg',(160,420,760,1100));sprite(c,'vip_line',(215,492,650,165),'stretch')
    text(c,(540,550),'军衔晋升',54,'#ffe39a',anchor='mm',stroke=2)
    sprite(c,'glow',(190,615,700,680),'contain');sprite(c,'merit3',(340,690,400,440),'contain')
    text(c,(540,1210),'大副',60,'#ffeaa2',anchor='mm',stroke=2)
    text(c,(540,1310),'新军衔显示在个人排名和公会任务板上',29,'#fff2ce',anchor='mm',width=800,stroke=1)
    button(c,(330,1415,420,90),'好的','orange',36)
    return c


def season_page():
    c=modal('V12','本期功勋',(90,350,900,1300))
    # Existing ocean remains outside the new native shell.
    text(c,(540,515),'参赛公会',35,anchor='mm')
    sprite(c,'row',(140,568,800,337));sprite(c,'flagbg',(170,600,155,190),'contain');sprite(c,'flagicon',(170,600,155,190),'contain')
    text(c,(365,605),'[1231]12313',35);sprite(c,'league4',(354,668,72,83),'contain');text(c,(445,702),'史诗联赛',31)
    text(c,(365,785),'组内第1名  ·  公会积分 15,061',29,width=540)
    text(c,(365,847),'会长  Player30978',28)
    text(c,(540,1000),'特别鸣谢',35,anchor='mm')
    sprite(c,'row_now',(140,1065,800,215));sprite(c,'rank1',(168,1091,112,128),'contain')
    text(c,(320,1110),'Player30978',34);text(c,(320,1180),'会长  ·  传奇船长',29)
    sprite(c,'merit_coin',(745,1128,47,47),'contain');text(c,(870,1150),'15,061',31,anchor='mm')
    button(c,(345,1445,390,90),'返回','blue',35)
    # Clear the old independent ornamental footer using the native wooden base.
    sprite(c,'bottom',(0,1745,1080,175),'stretch');sprite(c,'return',(20,1780,135,100),'contain')
    return c


BUILDERS=[main_page,board_page,fleet_page,rewards_page,ranking_page,merit_page,join_page,league_page,shop_page,rank_rewards_page,merit_up_page,season_page]
CHANGES=[['D02','D04','D01(仅视觉)'],['D05','D06','D07','D08(P2)'],['D09','D10','D11','D12(P2)'],['D13','D14','D15'],['D15','D16(P2)','D17'],['D19','D20(P2)'],['D21','D22(P2)'],['D21','D23','D24(P2)'],['D21','D25','D26','D27(P2)'],['D15','D21','D28','D29'],['D30(P2)'],['D21','D31','D32(P2)']]
EFFECT_NOTES=[
 '保留海图泳道与船只；紫绶带换纸面段位区，底栏/返回和主按钮换现役件。D03长会名布局本版未展开。',
 '纸面任务板与现役整格品质底；右侧示例接取详情、次数条及刷新文字层级。其他任务状态待实机。',
 '船与海景沿用原图；减少重复框，权益纸行、BP列头、品质格和领取勾统一。阶段切换和锁态待实机。',
 '双门槛保留；蓝金行换纸行，分页、已领勾与绿色主按钮统一。个人不足/可领取态待实机。',
 '纸面前三卡与现役奖牌、本人行、信息按钮和蓝色奖励按钮。前三减饰为P2备选；D18第四名以后未展开。',
 '五档军衔原图保留，纸面列表统一；当前行、已得勾和跳榜按钮按现役件表达。',
 '保留票面/罗盘/插画/票根与撕票结构；更换标题、图片关闭钮和主按钮。历史门槛0/航期0天仅为样例。',
 '五段徽章保留；改现役纸窗、棕标题、关闭钮与规则纸行；当前档用现役高亮行。',
 '幽灵船/港口主图保留；双档直接用LoginChoice现役卡框，重排包含关系、权益、奖励和已拥有状态。',
 '纸窗、五段筛选、双榜分页统一；名次奖行、奖牌和品质格取现役件。奖励多格与长数量待实机。',
 'P2：军衔和放射光保留，晋升文字层级/橙色按钮取VIP晋升件；背板复用通用纸窗。',
 '纸窗与纸面公会卡替换紫金横幅/蓝金统计卡；军衔、会旗和贡献分保留，鸣谢行统一层级。',
]


def build_all():
    global PAGE
    pages=[]
    for i,builder in enumerate(BUILDERS):
        PAGE=f'V{i+1:02}'
        image=builder().convert('RGB')
        target=OUT/(PAGE+'-optimized.png');image.save(target)
        pages.append({'id':PAGE,'path':str(target),'sha256':digest(target),'changes':CHANGES[i],
                      'ai_generated_regions':[], 'benchmark_pending':PAGE in ('V06','V08','V09','V11','V12')})
    LIB.save()
    (OUT/'retained-regions.json').write_text(json.dumps(REGIONS,ensure_ascii=False,indent=2),encoding='utf-8')
    (OUT/'pages.json').write_text(json.dumps(pages,ensure_ascii=False,indent=2),encoding='utf-8')
    # Full-screen contact sheet for visual review; no crop is applied.
    sheet=Image.new('RGB',(1080,4*555),'#e9e2d6')
    for i,p in enumerate(pages):
        im=Image.open(p['path']);im.thumbnail((345,510),Image.Resampling.LANCZOS);x=(i%3)*360+7;y=(i//3)*555
        sheet.paste(im,(x,y+35));ImageDraw.Draw(sheet).text((x,y+7),p['id'],font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',21),fill='#493627')
    sheet.save(OUT/'optimized-contact.jpg',quality=95)
    print(json.dumps({'pages':len(pages),'generated_regions':0,'out':str(OUT)},ensure_ascii=False))


def build_html():
    import io
    pages=json.loads((OUT/'pages.json').read_text(encoding='utf-8'))
    manifest=json.loads((CASE/'原生化排查_20261114/visual-pairs.json').read_text(encoding='utf-8'))
    cards=[]
    for p,meta in zip(pages,manifest['items']):
        columns=[]
        for label,source in [('现状',PAIRS[p['id']]['left']['image_path']),('优化后效果图',p['path']),('X3现役标杆',PAIRS[p['id']]['right']['image_path'])]:
            im=Image.open(source).convert('RGB');im.thumbnail((900,1600),Image.Resampling.LANCZOS);b=io.BytesIO();im.save(b,format='JPEG',quality=92,subsampling=0);data=base64.b64encode(b.getvalue()).decode()
            columns.append('<figure><figcaption>'+label+'</figcaption><img alt="'+html.escape(p['id']+' '+label)+'" src="data:image/jpeg;base64,'+data+'"></figure>')
        note='改动：'+' / '.join(p['changes'])+'。'+EFFECT_NOTES[int(p['id'][1:])-1]+'｜AI补边：无。'
        if p['benchmark_pending']:note+=' 标杆待实机补；本版用最接近的现役组件出图。'
        cards.append('<section id="'+p['id']+'"><h2>'+html.escape(p['id']+' '+meta['title'].split('：')[0])+'</h2><div class="triple">'+''.join(columns)+'</div><p>'+html.escape(note)+'</p></section>')
    doc='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>远航赛优化效果图 v1</title><style>
    body{margin:0;background:#ebe6dc;color:#473929;font:16px/1.6 "Microsoft YaHei",sans-serif}main{max-width:1880px;margin:auto;padding:25px}h1{font-size:30px}h2{font-size:23px}.triple{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}section{background:#fff;padding:20px;margin:26px 0;border:1px solid #d4c9b9;border-radius:8px}figure{margin:0}figcaption{text-align:center;font-size:20px;font-weight:bold;padding:10px;background:#f4ecdf}img{display:block;width:100%;height:auto;object-fit:contain;cursor:zoom-in}nav{display:flex;gap:8px;flex-wrap:wrap}a{color:#67451c;background:#fff5e5;padding:6px 12px}dialog{max-width:96vw;max-height:95vh;border:0;padding:12px}dialog img{width:auto;max-width:88vw;max-height:88vh;object-fit:contain}button{font-size:18px} @media(max-width:650px){main{padding:10px}.triple{gap:5px}section{padding:10px}figcaption{font-size:14px}}
    </style><main><h1>远航赛优化效果图 v1</h1><p>12页真组件拼装：底板、框体、标题、分页、按钮、关闭与品质格均反查现役prefab的sprite GUID；海图/船只/船票/军衔继续使用原素材。只出静态效果图，不代表已进游戏。</p><p>图源含10–11月历史实机，数值仅作原截图样例。5页精确标杆待实机补；所有页面AI补边均为0。点击图片放大。</p><nav>'''+''.join('<a href="#'+p['id']+'">'+p['id']+'</a>' for p in pages)+'</nav>'+''.join(cards)+'''</main><dialog id="zoom"><button onclick="this.parentNode.close()">关闭</button><img alt="放大查看"></dialog><script>document.querySelectorAll('section img').forEach(im=>im.onclick=()=>{document.querySelector('#zoom img').src=im.src;document.querySelector('#zoom').showModal()});</script></html>'''
    target=ROOT/'远航赛优化效果图_v1.html';target.write_text(doc,encoding='utf-8');print(json.dumps({'html':str(target),'bytes':target.stat().st_size},ensure_ascii=False))


def register_assets():
    failures=[]
    for alias,prefab,node in ALIASES:
        try:LIB.register(alias,prefab,node)
        except (ValueError,FileNotFoundError) as exc:failures.append({'alias':alias,'error':str(exc)})
    for i in range(1,6):
        try:LIB.register_dk('quality'+str(i),'Bg_CM_Item'+str(i-1),PROJECT/'Assets/Editor/Config/DisplayKey/Display_UI.asset',
            [PROJECT/'Assets/Res/UI/Spirits/CommonNew',PROJECT/'Assets/Res/UI/Spirits/Common/Shared'])
        except (ValueError,FileNotFoundError) as exc:failures.append({'alias':'quality'+str(i),'error':str(exc)})
    LIB.save();LIB.contact()
    (OUT/'unresolved-sprites.json').write_text(json.dumps(failures,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'registered':len(LIB.aliases),'failures':failures},ensure_ascii=False))
    return failures


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--assets-only',action='store_true');args=ap.parse_args()
    failures=register_assets()
    if not args.assets_only:
        if failures:raise SystemExit('Resolve source sprites before composing.')
        build_all();build_html()
