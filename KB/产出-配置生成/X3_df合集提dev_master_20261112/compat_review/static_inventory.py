import collections,csv,io,json,re,subprocess,sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8');csv.field_size_limit(2147483647)
HERE=Path(__file__).resolve().parent;REPO=r'C:\x3-project'
REFS={'master_base':'09848d7de4829bf8899a25e3ac87163e41b022a5','master_head':'b8b0c9949532d634daa8a4ba99a5234e88540f0c','dev_base':'1f264e71bce88f3d994ddfd5476f80dc9cd62dba','dev_head':'743acb4750e0cbebfdce19069d0d5a2907466125'}
def git(*args):return subprocess.check_output(['git','-C',REPO,*args])
def table(ref,path):
    rows=list(csv.reader(io.StringIO(git('show',ref+':'+path).decode('utf-8-sig')),delimiter='\t'))
    hdr=rows[5];return hdr,{r[0]:r for r in rows[6:] if r and r[0].isdigit()}
def rec(h,r):return {k:r[i] if i<len(r) else '' for i,k in enumerate(h) if k}
rp='gdconfig/tsv/Reward__Reward.tsv';report={'refs':REFS,'branches':{}}
for target in ['master','dev']:
    base=REFS[target+'_base'];head=REFS[target+'_head'];h,b=table(base,rp);hh,n=table(head,rp)
    assert 'RewardID' in h,(h,hh);idx=h.index('RewardID')
    removed=[rec(h,r) for k,r in b.items() if k not in n]
    beforegroups=collections.Counter(r[idx] for r in b.values());aftergroups=collections.Counter(r[idx] for r in n.values())
    groups=sorted(set(beforegroups)-set(aftergroups),key=int)
    touched_groups=sorted({r['RewardID'] for r in removed},key=int)
    deleted_ids=sorted(set(b)-set(n),key=int)
    assert touched_groups,'no deleted rows; do not run an empty pattern'
    pattern=r'(^|[^0-9])('+ '|'.join(touched_groups)+r')([^0-9]|$)'
    hits={}
    for label,ref in [('before',base),('after',head)]:
        p=subprocess.run(['git','-C',REPO,'grep','-n','-E',pattern,ref,'--','gdconfig/tsv'],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        assert p.returncode in [0,1],p.stderr
        raw=p.stdout.decode('utf-8','replace');(HERE/f'{target}_reward_refs_{label}.txt').write_text(raw,encoding='utf-8')
        hits[label]=[x for x in raw.splitlines() if ':gdconfig/tsv/Reward__Reward.tsv:' not in x]
    changed=git('diff','--name-only',base,head,'--','gdconfig/tsv').decode().splitlines()
    report['branches'][target]={'removed_physical_rows':len(removed),'removed_rows':removed,'removed_ids':deleted_ids,'completely_removed_reward_groups':groups,'touched_groups':{g:{'before':beforegroups[g],'after':aftergroups[g]} for g in touched_groups},'external_group_ref_hits':hits,'changed_tables':changed}
    print(target,'removedrows',len(removed),'groups',groups,'externalhits',len(hits['before']),len(hits['after']))
    for x in hits['after'][:15]:print('FINAL REF',x[:400])
selected={}
for name in ['ActvOnline__ActvOnline','ActvExchange__ActvExchange','ActvFishingGameRod__ActvFishingGameRod','Pack__ChainPack','Pack__Pack']:
    p='gdconfig/tsv/'+name+'.tsv';h,b=table(REFS['master_base'],p);hh,n=table(REFS['master_head'],p)
    def relevant(r):
        if name.startswith('ActvOnline'):return (len(r)>0 and r[0].startswith('100721')) or any(c.strip() in ['8501','8502','3749'] for c in r)
        if name.startswith('ActvExchange'):return any(c.strip() in ['8501','8502'] for c in r)
        if name.startswith('ActvFishing'):return r[0].startswith('212191')
        if name=='Pack__Pack':return r[0] in [str(x) for x in range(4903071,4903076)]
        return r[0]=='960'
    selected[name]={'before':[rec(h,r) for r in b.values() if relevant(r)],'after':[rec(hh,r) for r in n.values() if relevant(r)]}
report['selected_tables']=selected
(HERE/'static_inventory.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
for r in selected['ActvOnline__ActvOnline']['after']:print('AO',json.dumps({k:v for k,v in r.items() if v and k in ['ID','ActvType','ContentID','GroupId','Title','Desc','Name','ChainPackID']},ensure_ascii=False))
