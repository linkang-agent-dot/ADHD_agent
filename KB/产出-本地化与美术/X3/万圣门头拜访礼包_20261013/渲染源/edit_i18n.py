import io,sys
R=sys.argv[1]+'/gdconfig/tsv/'
def load(f):
    t=io.open(R+f,encoding='utf-8',newline='').read(); nl='\r\n' if '\r\n' in t else '\n'; return t.split(nl),nl
def save(f,L,nl): io.open(R+f,'w',encoding='utf-8',newline='').write(nl.join(L))
# tsv text tweaks
L,nl=load('FurnitureSkin__FurnitureSkin.tsv')
for i,l in enumerate(L):
    c=l.split('\t')
    if c[0] in ('1001014','2001019','3001015'): c[15]='万圣活动获取'; L[i]='\t'.join(c)
save('FurnitureSkin__FurnitureSkin.tsv',L,nl)
L,nl=load('Pack__Pack.tsv')
for i,l in enumerate(L):
    if l.split('\t')[0]=='211172': L[i]=l.replace('入手南瓜糖果屋横梁、地板与墙纸，装扮你的万圣酒馆！','入手南瓜糖果屋横梁、地板与墙纸，焕新你的庆典酒馆！')
save('Pack__Pack.tsv',L,nl)
# i18n
F='i18n/Text__Text.tsv'; L,nl=load(F)
def find(key):
    r=[i for i,l in enumerate(L) if key in l.split('\t')[0].split('|')]; assert len(r)==1,(key,r); return r[0]
OLD=L[find('TXT_Pack_Name_211142')].split('\t')[3:19]
NEW=['南瓜糖果屋','Pumpkin Candy House','Casa de Dulces Calabaza','Maison des Bonbons Citrouille','Rumah Permen Labu','Kürbis-Süßigkeitenhaus','호박 사탕 하우스','南瓜糖果屋','Тыквенный конфетный домик','Гарбузовий цукерковий будиночок','かぼちゃキャンディハウス','Casa delle Caramelle Zucca','Dyniowy Domek Cukierków','Casa de Doces Abóbora','Balkabağı Şeker Evi','บ้านลูกกวาดฟักทอง']
assert len(OLD)==16
bad=[]
def subst(cols,key):
    c=list(cols); c[0]=key
    for j in range(16):
        k=3+j
        if OLD[j] in c[k]: c[k]=c[k].replace(OLD[j],NEW[j])
        else: bad.append((key,j,c[k][:60]))
    c[1]='AI'; c[2]=''
    return c
newrows=[]
def from_src(srckey,newkey):
    newrows.append('\t'.join(subst(L[find(srckey)].split('\t'),newkey)))
# a) Pack name/desc 211172: rewrite in place
for k,src in [('TXT_Pack_Name_211172','TXT_Pack_Name_211142'),('TXT_Pack_Desc_211172','TXT_Pack_Desc_211142')]:
    i=find(k); assert L[i].split('\t')[0]==k
    L[i]='\t'.join(subst(L[find(src)].split('\t'),k))
# b) split 5609 off the 5608 row
i=find('TXT_ActvVisitPack_DailyRewardDesc_5609'); c=L[i].split('\t')
c[0]='|'.join(x for x in c[0].split('|') if x!='TXT_ActvVisitPack_DailyRewardDesc_5609'); L[i]='\t'.join(c)
from_src('TXT_ActvVisitPack_DailyRewardDesc_5608','TXT_ActvVisitPack_DailyRewardDesc_5609')
# c) new rows
from_src('TXT_FurnitureSkin_Name_1001013','TXT_FurnitureSkin_Name_1001014|TXT_FurnitureSkin_Name_2001019|TXT_FurnitureSkin_Name_3001015')
for s,n in [(152030,152033),(152031,152034),(152032,152035)]:
    from_src(f'TXT_Item_Name_{s}',f'TXT_Item_Name_{n}'); from_src(f'TXT_Item_Desc_{s}',f'TXT_Item_Desc_{n}')
from_src('TXT_ItemObtain_ObtainName_101117','TXT_ItemObtain_ObtainName_101118')
# d) append keys to shared rows
for anchor,keys in [('TXT_Item_ObtainTips_15486',['TXT_FurnitureSkin_SourceDesc_1001014','TXT_FurnitureSkin_SourceDesc_2001019','TXT_FurnitureSkin_SourceDesc_3001015']),('TXT_ItemObtain_ObtainDesc_101117',['TXT_ItemObtain_ObtainDesc_101118'])]:
    i=find(anchor); c=L[i].split('\t'); assert c[3] in ('万圣活动获取','通过活动获取'),c[3]
    c[0]=c[0]+'|'+'|'.join(keys); L[i]='\t'.join(c)
for r in newrows:
    for k in r.split('\t')[0].split('|'):
        assert not any(k in l.split('\t')[0].split('|') for l in L),('dup key',k)
# insert after TXT_Pack_Desc_211172
i=find('TXT_Pack_Desc_211172'); L[i+1:i+1]=newrows
save(F,L,nl)
print('new rows',len(newrows)); print('UNREPLACED',bad)
