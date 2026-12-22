import subprocess,sys,re,json
sys.stdout.reconfigure(encoding='utf-8')
R='origin/dev_festival'
def run(*a): return subprocess.run(['git','-C','C:/x3-project',*a],capture_output=True).stdout.decode('utf-8','replace')
def show(p): return run('show',f'{R}:{p}')
def ls(p): return run('ls-tree','-r','--name-only',R,'--',p).splitlines()
hs={l.split('\t')[0]:l.split('\t') for l in show('gdconfig/tsv/Hero__HeroSkin.tsv').splitlines() if l[:1].isdigit()}
ids=['103001','101706','101707','101708','101709','104006','104007','104008','104009','101710','104305','104504','104206','103003','103004','104010','102103','102803','103407','103005','101404','102005']
items={l.split('\t')[0] for l in show('gdconfig/tsv/Item__Item.tsv').splitlines() if l[:1].isdigit()}
reward=[x for x in (l.split('\t') for l in show('gdconfig/tsv/Reward__Reward.tsv').splitlines()) if len(x)>3 and x[1][:1].isdigit()]  # 首列 seq 可能为空，按 RewardID 列判（12-11 曾漏掉阶梯礼包行）
po=show('client/Assets/Res/Config/DisplayKey/Path_Role.asset')+show('client/Assets/Res/Config/DisplayKey/Path_Video.asset')+show('client/Assets/Res/Config/DisplayKey/Path_Club.asset')+show('client/Assets/Res/Config/DisplayKey/Path_Other.asset')
objp=dict(re.findall(r'- key: (DK_\S+)\r?\n\s+objPath: (.+?)\r?$',po,re.M))
allfiles=set(ls('client/Assets/Res'))
club=set(ls('client/Assets/Res/Video/HeroClubVideo')); masks=set(ls('client/Assets/Res/UI/Spirits/Club/images/mask'))
itm={k:(hs[k][11] if len(hs[k])>11 else '') for k in ids}
pat='|'.join(sorted({v for v in itm.values() if v}|set(ids)))
g=run('grep','-n','-w','-E',pat,R,'--','gdconfig/tsv',':!gdconfig/tsv/i18n','client/Assets/Scripts','server')
hits={}
for l in g.splitlines():
    f=l.split(':')[1]; 
    for t in re.findall(r'\b('+pat+r')\b',l): hits.setdefault(t,[]).append((f.split('/')[-1],l[:220]))
ACTS=['idle','greet','reject','touch_head_high','touch_head_low','touch_hand_high','touch_hand_low','touch_body_high','touch_body_low']
for k in ids:
    r=hs[k]; it=itm[k]; sr=next((c for c in r if 'Typ' in c),'')
    hidden=bool(re.search(r'actvstart.{0,40}Id\W+0\b',sr.replace('""','"')))
    rw=[x for x in reward if len(x)>3 and x[3]==it] if it else []
    other=sorted({f for f,_ in hits.get(it,[]) if f not in ('Reward__Reward.tsv','Item__Item.tsv','Hero__HeroSkin.tsv')}) if it else []
    codeit=[l for f,l in hits.get(it,[])+hits.get(k,[]) if f.endswith(('.cs','.go'))]
    dks=sorted(set(re.findall(r'DK_\w+','\t'.join(r))))
    bad=[d+(':未注册' if d not in objp else ':文件缺') for d in dks if d not in objp or 'client/'+objp[d] not in allfiles]
    hero=k[:4]; cl=[a for a in ACTS if f'client/Assets/Res/Video/HeroClubVideo/RoleF{hero}_{k}_{a}_sbs.mp4' in club]
    mk=any(f'RoleF{hero}_{k}_mask.png' in m for m in masks)
    print(f"{k} {r[2]}\n   隐藏={hidden} item={it or '-'}{'' if not it or it in items else '(Item行缺!)'} Reward发放{len(rw)}行{[x[1] for x in rw][:8]} 其他引用表{sorted(other)}\n   代码引用{len(codeit)} {[c[:120] for c in codeit][:3]}\n   DK{len(dks)} 坏{bad} 俱乐部{len(cl)}/9 mask={mk}")
