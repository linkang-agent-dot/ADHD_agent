import subprocess,csv,io,json,sys
csv.field_size_limit(10**9)
R='C:/x3-project'
SPEC={ # table: [cols]
 'ActvOnline__ActvOnline':[0,4],'ActvVoyage__ActvVoyage':[0],'ActvVoyage__ActvVoyageOtherReward':[0,2],
 'ActvVoyage__ActvVoyageIsland':[0,1],'ActvVoyage__ActvVoyageEvent':[0,1],'Item__Item':[0],'Reward__Reward':[0,1],
 'ActvBattlePassScore__BattlePassScore':[0],'ActvBattlePassScore__BattlePassScoreReward':[0,1],'Pack__Pack':[0],
 'ActvExchange__ActvExchange':[0,1],'ActvPuzzle__ActvPuzzle':[0],'ActvPuzzle__ActvPuzzleReward':[0,3],
 'ActvTask__ActvTask':[0,2],'ActvOnline__ActvGroupSchedule':[0],'ActvOnline__ActvEmbeddedTask':[0],'Pack__AchievePack':[0],
 'Pack__PackTypeInfo':[0],'ItemObtain__ItemObtain':[0]}
def git(*a): return subprocess.run(['git','-C',R]+list(a),capture_output=True).stdout
refs=[l.split()[1] for l in git('for-each-ref','--format=%(committerdate:short) %(refname:short)','refs/remotes/origin').decode().splitlines() if l.split()[0]>='2026-11-15']
for b in ['origin/dev','origin/dev_festival','origin/qa','origin/master']:
    if b not in refs: refs.append(b)
out={}
for t,cols in SPEC.items():
    p=f'gdconfig/tsv/{t}.tsv'
    blobs={}
    for r in refs:
        h=git('rev-parse',f'{r}:{p}').decode().strip()
        if h and len(h)==40: blobs.setdefault(h,[]).append(r)
    vals={c:{} for c in cols}
    for h,rs in blobs.items():
        txt=git('cat-file','-p',h).decode('utf-8','replace')
        for row in csv.reader(io.StringIO(txt),delimiter='\t'):
            for c in cols:
                if len(row)>c and row[c].strip().isdigit():
                    vals[c].setdefault(row[c].strip(),rs[0])
    out[t]={str(c):vals[c] for c in cols}
    print(t,len(blobs),'blobs',{c:len(v) for c,v in vals.items()},file=sys.stderr)
json.dump({'refs':refs,'taken':out},open('taken.json','w',encoding='utf-8'))
