import sys,re,glob,os,collections
sys.path.insert(0,os.path.dirname(__file__))
from tl import *
FILES={os.path.basename(p)[:-4].split('__')[-1]:os.path.basename(p)[:-4] for p in glob.glob(TSV+'/*.tsv')}
ALLOWED={'Reward','Pack','ChainPack','BattlePassScore','BattlePassScoreReward','ActvExchange','ActvTask','ActvVoyage','ActvVoyageOtherReward','ActvVoyageIsland','ActvVoyageEvent','ActvVoyageLevel','AchievePack','RuleTips','ActvPuzzle','ActvPuzzleReward','ActvPuzzleTask','ActvKvkTask','MemorialCard','MemorialCardLevel','ItemObtain','RankCfg','RankRewardSlotCfg','PackTypeInfo','MarqueeRuntips'}
DEF={'Reward':'RewardID'}
def T(n): return load(FILES[n])
def cols(n): return T(n)[0][5]
def refs(n): return T(n)[0][2]
def walk(start, allowed=ALLOWED, extra=None):
    seen=collections.OrderedDict()
    st=list(start)
    while st:
        n,c,v=st.pop()
        if (n,c,v) in seen: continue
        h,d=T(n); j=h[5].index(c)
        rows=[r for r in d if len(r)>j and r[j]==v]
        seen[(n,c,v)]=[r[0] for r in rows]
        for r in rows:
            for k,val in enumerate(r):
                if k>=len(h[2]) or not h[2][k] or not val: continue
                ref=h[2][k]; rn=ref.split('.')[0]
                if rn not in allowed: continue
                rc=ref.split('.')[1] if '.' in ref else DEF.get(rn, T(rn)[0][5][0])
                for tok in re.findall(r'\d+',val):
                    if tok!='0': st.append((rn,rc,tok))
            if extra: st.extend(extra(n,h,r))
    return seen
CT={'28':('ActvVoyage','ID'),'22':('BattlePassScore','ID'),'13':('ActvExchange','ContentID'),'18':('ActvPuzzle','ID'),'5':('ActvTask','ContentID'),'39':('ActvKvkTask','Group')}
def aoextra(n,h,r):
    if n=='ActvOnline':
        t=CT.get(r[5]); 
        if t: return [(t[0],t[1],r[4])]
    return []
def aoclosure(aoid):
    a=set(ALLOWED)|{'ActvOnline_'}
    s=walk([('ActvOnline','ID',str(aoid))],allowed=ALLOWED|{'ActvKvkTask'},extra=aoextra)
    out=collections.defaultdict(set)
    for (n,c,v),ids in s.items():
        for i in ids: out[n].add(i)
    return out
