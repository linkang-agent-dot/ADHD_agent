import io,sys
T=sys.argv[1]+'/gdconfig/tsv/'
NAME='南瓜糖果屋'
def load(f):
    t=io.open(T+f,encoding='utf-8',newline='').read(); nl='\r\n' if '\r\n' in t else '\n'
    return t.split(nl),nl
def save(f,L,nl): io.open(T+f,'w',encoding='utf-8',newline='').write(nl.join(L))
def idx(L,id_):
    r=[i for i,l in enumerate(L) if l.split('\t')[0]==str(id_)]; assert len(r)==1,(id_,r); return r[0]
def absent(L,id_): assert not any(l.split('\t')[0]==str(id_) for l in L),('ID taken',id_)
def clone(L,src,new,ch,after=None):
    absent(L,new); i=idx(L,src); c=L[i].split('\t'); c[0]=str(new)
    for k,v in ch.items(): c[k]=v
    L.insert(idx(L,after)+1 if after else i+1,'\t'.join(c))
def edit(L,id_,ch,expect=None):
    i=idx(L,id_); c=L[i].split('\t')
    for k,v in ch.items():
        if expect and k in expect: assert c[k]==expect[k],(id_,k,c[k])
        c[k]=v
    L[i]='\t'.join(c)
# 1 FurnitureSkin
f='FurnitureSkin__FurnitureSkin.tsv'; L,nl=load(f)
common={1:NAME,14:'1518',15:'万圣节活动获取',17:'509',18:'211172'}
clone(L,1001013,1001014,{**common,3:'DK_icon_jiaju_hw26_3',8:'DK_Furniture_Door_Skin13',9:'DK_Furniture_Column_Skin13',10:'DK_Furniture_Wall_Skin13'})
clone(L,2001018,2001019,{**common,3:'DK_icon_jiaju_hw26_1',11:'DK_FurnitureFloor_13'})
clone(L,3001014,3001015,{**common,3:'DK_icon_jiaju_hw26_2',11:'DK_Wallpaper_13'})
save(f,L,nl)
# 2 TimeCycle
f='TimeCycle__TimeCycle.tsv'; L,nl=load(f)
clone(L,1517,1518,{1:'活动-26万圣节-门头装扮展示(南瓜糖果屋)-2026/10/16 UTC 0点开，持续23天',5:'2026-10-16 00:00:00',7:'22d23h59m59s'})
save(f,L,nl)
# 3 ItemObtain
f='ItemObtain__ItemObtain.tsv'; L,nl=load(f)
clone(L,101117,101118,{1:'装潢图鉴-26万圣-拜访礼包',5:'105608',6:'DK_img_Activity_halloween_icon_7',7:NAME})
save(f,L,nl)
# 4 Item
f='Item__Item.tsv'; L,nl=load(f)
for src,new,part,skin,icon in [(152030,152033,'横梁','1001014','DK_icon_jiaju_hw26_3'),(152031,152034,'地板','2001019','DK_icon_jiaju_hw26_1'),(152032,152035,'墙纸','3001015','DK_icon_jiaju_hw26_2')]:
    c=L[idx(L,src)].split('\t')
    ch={1:f'{NAME}（{part}）',2:'节庆-26万圣节',3:f'使用后可获得{part}：{NAME}',8:skin,10:'101118'}
    assert c[8] in ('1001013','2001018','3001014') and c[10]=='101117', c[:12]
    ic=[k for k,v in enumerate(c) if v.startswith('DK_icon_jiaju_anniv2')]; assert len(ic)==1; ch[ic[0]]=icon
    clone(L,src,new,ch,after=(new-1 if new>152033 else 152032))
save(f,L,nl)
# 5 Reward 211172
f='Reward__Reward.tsv'; L,nl=load(f)
for rid,item,desc in [(16151065,'152033',f'{NAME}（横梁）'),(16151066,'152034',f'{NAME}（地板）'),(16151067,'152035',f'{NAME}（墙纸）'),(16151068,None,'钻石'),(16151069,None,'VIP点数')]:
    i=idx(L,rid); c=L[i].split('\t'); assert c[1]=='211172'
    if item: c[3]=item
    c[4]=desc; L[i]='\t'.join(c)
save(f,L,nl)
# 6 Pack 211172
f='Pack__Pack.tsv'; L,nl=load(f)
i=idx(L,211172); c=L[i].split('\t')
for k,v in enumerate(c):
    if v=='DK_icon_jiaju_anniv2_3': c[k]='DK_icon_jiaju_hw26_3'
    elif v=='2周年典藏': c[k]=NAME
    elif v.startswith('入手2周年典藏'): c[k]=f'入手{NAME}横梁、地板与墙纸，装扮你的万圣酒馆！'
    elif v.startswith('【占位-等万圣门头】26万圣节-拜访门头礼包'): c[k]='26万圣节-拜访门头礼包99.99(南瓜糖果屋)'
L[i]='\t'.join(c); save(f,L,nl)
# 7 VisitPack 5609
f='ActvVisitPack__ActvVisitPack.tsv'; L,nl=load(f)
i=idx(L,5609); c=L[i].split('\t')
c[1]='26万圣节-拜访(南瓜糖果屋)'
c[7]=c[7].replace('2周年典藏',NAME)
c[8]='DK_img_Activity_hw_visit_pack'
L[i]='\t'.join(c); save(f,L,nl)
# 8 ActvOnline 105608 (IsOn stays 0)
f='ActvOnline__ActvOnline.tsv'; L,nl=load(f)
i=idx(L,105608); c=L[i].split('\t')
assert c[6]=='0'
c[1]='【IsOn=0·待换万圣邀请函/拜访奖励后再开】26万圣节-拜访礼包(门头=南瓜糖果屋)'
k=c.index('DK_img_Activity_anniv_visit_bg'); c[k]='DK_img_Activity_hw_visit_bg'
L[i]='\t'.join(c); save(f,L,nl)
print('ok')
