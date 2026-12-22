from t import load
import sys, collections
def tab(n):
    H,rows,_,_=load(n); return H,[dict(zip(H,r)) for r in rows if r and r[0]]
L=lambda s:[int(x) for x in s.split('|') if x!=''] if s else []
_,items=tab('Item__Item'); I={r['ID'] for r in items}
_,rw=tab('Reward__Reward'); RG=collections.defaultdict(list)
for r in rw: RG[r['RewardID']].append(r)
_,ao=tab('ActvOnline__ActvOnline'); A={r['ID']:r for r in ao}
def T(n): _,x=tab('ActvMonsterMonopoly%s__ActvMonsterMonopoly%s'%(n,n)); return {r['ID']:r for r in x}
C,S,M,G,K,R,MG,RC,OR=[T(x) for x in ('Cfg','Square','Monster','Group','Skill','Resistance','Magic','Recover','OtherReward')]
_,pk=tab('Pack__Pack'); P={r['ID']:r for r in pk}
_,ex=tab('ActvExchange__ActvExchange'); _,gs=tab('ActvOnline__ActvGroupSchedule')
err=[]; usedR=set(); n=0
def need(c,msg):
    global n; n+=1
    if not c: err.append(msg)
def rew(g,ctx):
    usedR.add(str(g)); need(str(g) in RG, f'{ctx}: Reward组{g}不存在')
for aid in ('151001','151002'):
    a=A[aid]; need(a['ActvType']=='510',aid); c=C.get(a['ContentID']); need(c,f'{aid} Content缺')
    need(c['Enabled']=='1' and c['ActivityType']=='510' and c['BoardSize']=='16' and c['DiceSides']=='6','cfg flags')
    for k in ('NormalDiceItemID','SpecificDiceItemID'): need(c[k] in I,f'{aid} {k}')
    sq=L(c['SquareIDs']); need(len(sq)==16,'16格')
    types=[int(S[str(s)]['SquareType']) for s in sq]; need(types[0]==0,'起点首项')
    cnt=collections.Counter(types); need([cnt[i] for i in range(8)]==[1,1,2,2,2,3,1,4],f'配比{cnt}')
    mons=L(c['IntervalMonsterIDs'])
    for gid in L(c['MonsterGroupIDs']):
        need(str(gid) in G,f'group {gid}'); mons+=L(G[str(gid)]['MonsterIDs'])
    for mid in mons:
        m=M.get(str(mid)); need(m,f'monster {mid}')
        for s in L(m['SkillIDs']): need(str(s) in K,f'skill {s}')
        need(len(L(m['SkillIDs']))==len(L(m['SkillWeights'])),'skill pair')
        for r_ in L(m['ResistanceIDs']): need(str(r_) in R,f'res {r_}')
        rew(m['RollRewardID'],mid); rew(m['KillRewardID'],mid)
        st=L(m['StageRewardIDs']); need(len(st)==4,'stage4')
        for s in st: rew(s,mid)
    for mg in L(c['MagicIDs']): need(str(mg) in MG,f'magic {mg}')
    rcs=[r for r in RC.values() if r['GroupID']==c['RecoverDropGroupID']]; need(rcs,'recover grp')
    for r_ in rcs: rew(r_['RewardID'],'recover')
    org=[r for r in OR.values() if r['Group']==c['OtherRewardGroupID']]; need(len(org)==5,'OtherReward 5档')
    for r_ in org: need(int(r_['NeedDamage'])>0,'need>0'); rew(r_['RewardID'],'otherreward')
    for k in ('PiggyBankPackID','PiggyBankPackID2','PiggyBankPackID3'):
        p=P.get(c[k]); need(p,f'pack {c[k]}'); rew(p['Content'],'pack')
    for it in [x.split(',') for x in a['ItemRecycle'].split('|') if x]:
        need(it[0] in I,'recycle item'); rew(it[1],'recycle')
for r_ in [r for r in rw if r['RewardID'] in usedR]:
    if r_['ItemType']=='1': need(r_['ItemID'] in I,f"reward {r_['RewardID']} item {r_['ItemID']}")
for e in [e for e in ex if e['ContentID'] in ('151003','151004')]:
    need(e['ChangeItem'] in I and e['NeedItem'] in I,f"exch {e['ID']}")
for g in [g for g in gs if g['ID'] in ('15101','15102')]:
    need(g['MainActvID'] in A and g['ActvID'] in A,'gs')
# reader ValidateProgress 模拟（现金罐）
for cid in ('51001','51002'):
    c=C[cid]
    for k in ('PiggyBankPackID','PiggyBankPackID2','PiggyBankPackID3'):
        p=P[c[k]]; print('reader现金罐检查', cid, c[k], 'Price=',p['Price'], '=> 服务端reader会拒绝' if p['Price'] else 'ok')
print('checks',n,'errors',len(err)); [print(' ',e) for e in err[:30]]
