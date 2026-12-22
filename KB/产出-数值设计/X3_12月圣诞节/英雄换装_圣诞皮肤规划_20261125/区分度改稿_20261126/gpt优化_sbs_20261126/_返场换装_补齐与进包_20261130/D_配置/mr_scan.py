import os,json,urllib.request,re,sys
T=os.environ['GITLAB_TAP4FUN_TOKEN']; B='https://git.tap4fun.com/api/v4/projects/x3%2Fx3-project'
def g(u):
    return json.loads(urllib.request.urlopen(urllib.request.Request(B+u,headers={'PRIVATE-TOKEN':T}),timeout=120).read().decode('utf-8'))
ids=sys.argv[1:]
pat=re.compile(r'(?<![0-9])('+'|'.join(ids)+r')(?![0-9])')
mrs=[]
for p in range(1,6):
    r=g(f'/merge_requests?state=opened&per_page=100&page={p}')
    mrs+=r
    if len(r)<100: break
print('opened MRs',len(mrs))
for m in mrs:
    try: ch=g(f"/merge_requests/{m['iid']}/changes?access_raw_diffs=true")
    except Exception as e: print('ERR',m['iid'],e); continue
    hits=set()
    for c in ch.get('changes',[]):
        for mm in pat.findall(c.get('diff','')+c['new_path']): hits.add(mm)
    if hits: print('!%s %s -> %s : %s'%(m['iid'],m['source_branch'],m['target_branch'],sorted(hits)))
