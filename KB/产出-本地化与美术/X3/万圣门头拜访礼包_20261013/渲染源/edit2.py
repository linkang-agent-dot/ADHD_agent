import io,sys
R=sys.argv[1]+'/gdconfig/tsv/'
def load(f):
    t=io.open(R+f,encoding='utf-8',newline='').read(); nl='\r\n' if '\r\n' in t else '\n'; return t.split(nl),nl
def save(f,L,nl): io.open(R+f,'w',encoding='utf-8',newline='').write(nl.join(L))
def idx(L,id_,col=0):
    r=[i for i,l in enumerate(L) if l.split('\t')[col]==str(id_)]; assert len(r)==1,(id_,r); return r[0]
def absent(L,id_): assert not any(l.split('\t')[0]==str(id_) for l in L),('taken',id_)
def clone(L,src,new,ch,after=None):
    absent(L,new); i=idx(L,src); c=L[i].split('\t'); c[0]=str(new)
    for k,v in ch.items(): c[k]=v
    L.insert(idx(L,after)+1 if after else i+1,'\t'.join(c))
NAME='南瓜糖果屋'; INV='万圣邀请函'
# Item 1240
f='Item__Item.tsv'; L,nl=load(f)
c=L[idx(L,1229)].split('\t'); ic=[k for k,v in enumerate(c) if v=='DK_icon_global_anniversary_invitation']; ob=[k for k,v in enumerate(c) if v=='100555']; assert len(ic)==1 and len(ob)==1
clone(L,1229,1240,{1:INV,3:f'持有邀请函拜访拥有【{NAME}】装扮的酒馆，可获得额外奖励！',ic[0]:'DK_icon_global_hw_invitation',ob[0]:'100590'},after=1239)
save(f,L,nl)
# ItemObtain 100590
f='ItemObtain__ItemObtain.tsv'; L,nl=load(f)
clone(L,100555,100590,{1:'26万圣-拜访礼包(万圣邀请函)',5:'105608',6:'DK_img_Activity_halloween_icon_7',7:NAME},after=100589)
save(f,L,nl)
# Reward 2095 (x5) / 2096 (x1)
f='Reward__Reward.tsv'; L,nl=load(f)
last=max((int(l.split('\t')[0]) for l in L[3:] if l.split('\t')[0].isdigit() and 16151060<=int(l.split('\t')[0])<16151080))
for src,new,grp,qty in [(16104191,16151080,'2095','5'),(16104190,16151081,'2096','1')]:
    c=L[idx(L,src)].split('\t'); assert c[3]=='1226'
    absent(L,new); c[0]=str(new); c[1]=grp; c[3]='1234'; c[4]='万圣夜钥匙'; c[5]=qty; c[11]='26万圣节-拜访奖励'; c[-1]=str(new)
    L.insert(idx(L,last)+1,'\t'.join(c)); last=new
save(f,L,nl)
# VisitPackReward group 9
f='ActvVisitPack__ActvVisitPackReward.tsv'; L,nl=load(f)
i=idx(L,152)
for n,(rid,times) in enumerate([(153,'10'),(154,'20'),(155,'30'),(156,'50')]):
    absent(L,rid); L.insert(i+1+n,'\t'.join([str(rid),'9','333',times,'1','2095']))
save(f,L,nl)
# VisitPack 5609
f='ActvVisitPack__ActvVisitPack.tsv'; L,nl=load(f)
i=idx(L,5609); c=L[i].split('\t'); assert c[3]=='8' and c[4]=='1229' and c[6]=='2091'
c[3]='9'; c[4]='1240'; c[6]='2096'; c[7]=c[7].replace('周年邀请函',INV); L[i]='\t'.join(c); save(f,L,nl)
# RuleTips 16072
f='RuleTips__RuleTips.tsv'; L,nl=load(f)
c=L[idx(L,16064)].split('\t'); c[0]='16072'; c[2]='万圣之约'; c[3]=c[3].replace('2周年典藏',NAME).replace('周年邀请函',INV); assert '周年' not in c[3]
absent(L,16072); L.insert(idx(L,16071)+1,'\t'.join(c)); save(f,L,nl)
# ActvOnline 105608
f='ActvOnline__ActvOnline.tsv'; L,nl=load(f)
i=idx(L,105608); c=L[i].split('\t'); assert c[6]=='0' and c[13]=='16064' and c[33]=='1226|1057'
c[1]='26万圣节-拜访礼包(门头=南瓜糖果屋)'; c[6]='1'; c[13]='16072'; c[33]='1234|1057'; L[i]='\t'.join(c); save(f,L,nl)
print('cfg ok')
# ---------- i18n ----------
F='i18n/Text__Text.tsv'; L,nl=load(F)
def find(k):
    r=[i for i,l in enumerate(L) if k in l.split('\t')[0].split('|')]; assert len(r)==1,(k,r); return r[0]
cols=lambda k: L[find(k)].split('\t')
OLDN=cols('TXT_Pack_Name_211142')[3:19]; NEWN=cols('TXT_Pack_Name_211172')[3:19]
OLDI=cols('TXT_Item_Name_1229')[3:19]
NEWI=['万圣邀请函','Halloween Invitation','Invitación de Halloween',"Invitation d'Halloween",'Undangan Halloween','Halloween-Einladung','할로윈 초대장','萬聖邀請函','Приглашение на Хэллоуин','Запрошення на Гелловін','ハロウィン招待状','Invito di Halloween','Zaproszenie Halloweenowe','Convite de Halloween','Cadılar Bayramı Davetiyesi','บัตรเชิญฮาโลวีน']
def subst(src,newkey):
    c=list(cols(src)); c[0]=newkey; c[1]='AI'; c[2]=''
    for j in range(16):
        c[3+j]=c[3+j].replace(OLDN[j],NEWN[j]).replace(OLDI[j],NEWI[j])
    return c
newrows=[]
r=cols('TXT_Item_Name_1229'); r[0]='TXT_Item_Name_1240'; r[1]='AI'; r[2]=''; r[3:19]=NEWI; newrows.append(r)
newrows.append(subst('TXT_Item_Desc_1229','TXT_Item_Desc_1240'))
newrows.append(subst('TXT_RuleTips_Content_16064','TXT_RuleTips_Content_16072'))
# 5609 desc in place
i=find('TXT_ActvVisitPack_DailyRewardDesc_5609'); c=L[i].split('\t')
for j in range(16): c[3+j]=c[3+j].replace(OLDI[j],NEWI[j])
L[i]='\t'.join(c)
# append keys to shared rows
def addkey(anchor,k):
    i=find(anchor); c=L[i].split('\t'); c[0]+='|'+k; L[i]='\t'.join(c); return c[3]
print('obtainname->',addkey('TXT_ItemObtain_ObtainName_101118','TXT_ItemObtain_ObtainName_100590'))
print('obtaindesc->',addkey('TXT_ItemObtain_ObtainDesc_101118','TXT_ItemObtain_ObtainDesc_100590'))
try: print('ruletitle->',addkey('TXT_ActvOnline_ActvName_105608','TXT_RuleTips_Title_16072'))
except AssertionError as e: print('NO ActvName_105608 row',e)
for r in newrows:
    assert not any(r[0] in l.split('\t')[0].split('|') for l in L),r[0]
i=find('TXT_ItemObtain_ObtainName_101118'); L[i+1:i+1]=['\t'.join(r) for r in newrows]
save(F,L,nl)
# leftover scan
ANN=['周年','週年','Anniversary','Aniversario','Anniversaire','Ulang Tahun','Anniversary','Jubiläum','주년','Юбил','Ювіл','アニバーサリー','Anniversario','Rocznic','Aniversário','Yıl Dönümü','ครบรอบ','2 года','2 роки','2周年']
for k in ['TXT_Item_Desc_1240','TXT_RuleTips_Content_16072','TXT_ActvVisitPack_DailyRewardDesc_5609']:
    c=cols(k)
    for j in range(16):
        hit=[a for a in ANN if a in c[3+j]]
        if hit: print('LEFT',k,j,hit,c[3+j][:200])
print('i18n ok')
