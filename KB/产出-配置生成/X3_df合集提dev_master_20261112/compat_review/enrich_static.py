import collections,csv,hashlib,io,json,re,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;REPO=r'C:\x3-project';csv.field_size_limit(2147483647)
report=json.loads((HERE/'static_inventory.json').read_text(encoding='utf-8'));refs=report['refs']
def git(*args):return subprocess.check_output(['git','-C',REPO,*args])
def table(ref,path):
    rows=list(csv.reader(io.StringIO(git('show',ref+':'+path).decode('utf-8-sig')),delimiter='\t'));return rows[5],{r[0]:r for r in rows[6:] if r and r[0]}
proof={}
for t in ['master','dev']:
    d=report['branches'][t];groups=set(d['touched_groups']);after=refs[t+'_head'];before=refs[t+'_base']
    paths=sorted({s.split(':',2)[1] for s in d['external_group_ref_hits']['after']});hits=[]
    for path in paths:
        h,old=table(before,path);hh,new=table(after,path)
        for key,row in new.items():
            for ci,cell in enumerate(row):
                ids=set(re.findall(r'\d+',cell))&groups
                if ids:
                    hits.append({'table':path,'row':key,'field':hh[ci] if ci<len(hh) else str(ci),'ids':sorted(ids),'cell':cell,'row_unchanged':old.get(key)==row})
    missing=[x for x in hits if any(d['touched_groups'][g]['after']==0 for g in x['ids'])]
    assert not missing
    oldgroups={}
    h,rows=table(after,'gdconfig/tsv/Reward__Reward.tsv');idx=h.index('RewardID')
    for g in ['82062182','82062183']:oldgroups[g]=[dict(zip(h,r)) for r in rows.values() if r[idx]==g]
    proof[t]={'deleted_physical_row_count':d['removed_physical_rows'],'affected_reward_groups':len(groups),'completely_deleted_groups':d['completely_removed_reward_groups'],'semantic_ref_hits':hits,'ref_hit_count':len(hits),'unchanged_row_ref_hits':sum(x['row_unchanged'] for x in hits),'missing_group_references':missing,'examples':oldgroups}
    print(t,'touchedgroups',len(groups),'semanticrefs',len(hits),'unchanged',sum(x['row_unchanged'] for x in hits),'missing',len(missing),'examples', {k:len(v) for k,v in oldgroups.items()})
(HERE/'reward_reference_proof.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
# Record exact baseline signatures and relevant immutable source hashes.
base='a1e0d5501d2';pkg='client/Packages/com.tfw.resources@0.3.32/Runtime/'
files=['ResourceMgr.API.cs','ResourceMgr.AssetBind.cs','ResourceMgr.cs','Framework.Resource.asmdef'];signatures=[]
patterns={'ResourceMgr.API.cs':r'public static async UniTask<Sprite> LoadSpriteAsync\(object owner, string assetPath, CancellationToken cancellationToken\)', 'ResourceMgr.AssetBind.cs':r'public static void BindAsset\(object owner, string assetName\)', 'ResourceMgr.cs':r'public static bool Exists\(string assetPath, bool localExist = false\)|public static Sprite DefaultSprite'}
for name in files:
    path=pkg+name;b=git('show',base+':'+path);txt=b.decode('utf-8-sig');rows=txt.splitlines()
    for i,line in enumerate(rows,1):
        if name in patterns and re.search(patterns[name],line):signatures.append({'path':path,'line':i,'declaration':line.strip()})
    if name.endswith('asmdef'):signatures.append({'path':path,'assembly':json.loads(txt)['name']})
assert len([s for s in signatures if 'declaration' in s])==4,signatures
changed=git('diff','--name-only',base,refs['master_head'],'--',pkg).decode().splitlines()
(HERE/'resource_api_proof.json').write_text(json.dumps({'baseline':git('rev-parse',base).decode().strip(),'source_tip':refs['master_head'],'signatures':signatures,'package_runtime_changed_paths':changed,'interpretation':'object owner accepts Image/GameObject implicitly; Exists optional bool is passed by C# caller; no missing method in named baseline. Actual installed package/runtime not tested.'},ensure_ascii=False,indent=2),encoding='utf-8')
print('baseline ResourceMgr declarations',len(signatures),'changed package runtime paths',len(changed))
selected=report['selected_tables']
for name in ['ActvFishingGameRod__ActvFishingGameRod','ActvExchange__ActvExchange','Pack__ChainPack']:
    for side in ['before','after']:
        rr=selected[name][side]
        if name.startswith('ActvExchange'):
            print(name,side,'rows',len(rr),'counts',dict(collections.Counter(r.get('ContentID') for r in rr)))
        else:print(name,side,json.dumps(rr,ensure_ascii=False)[:4000])
print('AO fishing',json.dumps([{k:v for k,v in r.items() if v and k in ['ID','Name','Title','ActvType','TimeCycle','TimeCycleID','ContentID','GroupId','ChainPackID']} for r in selected['ActvOnline__ActvOnline']['after'] if r['ID'] in ['10072106','10072107','10072108','10072109']],ensure_ascii=False))
