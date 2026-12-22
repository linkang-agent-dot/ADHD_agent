import csv,io,subprocess,sys
sys.stdout.reconfigure(encoding='utf-8')
BR=['origin/dev','origin/dev_festival','origin/dev_festival_10']
cache={}
def col(t,c):
    s=set()
    for b in BR:
        k=(b,t)
        if k not in cache:
            raw=subprocess.run(['git','-C',r'C:\x3-project','show',f'{b}:gdconfig/tsv/{t}.tsv'],capture_output=True).stdout.decode('utf-8','replace')
            cache[k]=list(csv.reader(io.StringIO(raw),delimiter='\t'))
        for r in cache[k][6:]:
            if len(r)>c and r[c].strip().lstrip('-').isdigit(): s.add(int(r[c]))
    return s
Q=[('Item__Item',0,[(1230,1260),(5302200,5302220),(82010,82040)]),
('Hero__HeroSkin',0,[(102201,102210)]),
('PlayerTitle__PlayerTitle',0,[(100,130)]),
('Personalize__PersonalizeAvatarFrameCfg',0,[(10090,10110)]),
('ActvCrafting__ActvCrafting',0,[(1515,1530)]),
('ActvCrafting__ActvCraftingReward',1,[(115,130)]),
('ActvCrafting__ActvCraftingReward',0,[(11700,13100)]),
('ActvCrafting__ActvCraftingOtherReward',1,[(1015,1030)]),
('ActvCrafting__ActvCraftingOtherReward',0,[(10300,10400)]),
('Rank__RankCfg',0,[(2008,2040)]),
('Rank__RankRewardSlotCfg',0,[(1005100,1005200)]),
('ActvOnline__ActvOnline',0,[(101020,101060),(102255,102275),(101340,101365),(100600,100640),(103900,103920)]),
('ActvOnline__ActvGroup',0,[(140,175)]),
('ActvOnline__ActvGroupSchedule',0,[(10740,10800)]),
('ActvOnline__ActvEmbeddedTask',0,[(1,20)]),
('ActvBattlePassScore__BattlePassScore',0,[(2255,2280)]),
('ActvBattlePassScore__BattlePassScoreReward',1,[(160,185)]),
('ActvExchange__ActvExchange',1,[(1340,1365)]),
('Pack__ChainPack',0,[(705,730)]),
('RuleTips__RuleTips',0,[(16055,16090),(40000,40040)]),
('Reward__Reward',1,[(62000,62500),(63000,63400),(64000,64600),(65000,65600),(66000,66600)]),
('Reward__Reward',0,[(16102000,16106000),(16106000,16110000)]),
('Pack__Pack',0,[(130060,130110),(211100,211200),(212000,212100),(213000,213100)]),
('ActvTask__ActvTask',1,[(600,640)]),
('ActvKVKTask__ActvKvkTask',1,[(3900,3920)]),
]
for t,c,rs in Q:
    s=col(t,c)
    for lo,hi in rs:
        used=sorted(x for x in s if lo<=x<=hi)
        free=[x for x in range(lo,hi+1) if x not in s]
        # compress free
        runs=[];st=None
        for x in free:
            if st is None: st=pr=x
            elif x==pr+1: pr=x
            else: runs.append((st,pr)); st=pr=x
        if st is not None: runs.append((st,pr))
        print(f'{t}[{c}] {lo}-{hi}: used max={max(used) if used else None} n={len(used)} | free runs: {[f"{a}-{b}" if a!=b else str(a) for a,b in runs][:6]}')
