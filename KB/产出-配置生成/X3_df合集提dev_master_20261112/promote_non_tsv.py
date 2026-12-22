"""Per-source three-way content promotion. No cherry-pick; conflicts stop before writing target files."""
import argparse, hashlib, json, os, re, subprocess
from pathlib import Path

HERE=Path(__file__).resolve().parent
INV=json.loads((HERE/'source_mrs.json').read_text(encoding='utf-8'))
ap=argparse.ArgumentParser();ap.add_argument('target',choices=['dev','master']);ap.add_argument('--apply',action='store_true');a=ap.parse_args()
WT=Path(fr'D:\x3p-wt-bf-df-sync-{a.target}-20261112')
WANTED={5441,5450,5451,5465,5350,5327,5471,5466,5478,5479}
EXCLUDE={'client/Assets/Scripts/CSShared/Common/Version/VersionControl.cs'}
def git(*args,check=True):
    p=subprocess.run(['git','-C',str(WT),*args],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    if check and p.returncode:raise RuntimeError(p.stderr.decode('utf-8','replace'))
    return p.stdout if p.returncode==0 else None
batch=subprocess.Popen(['git','-C',str(WT),'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
blob_cache={}
def show(ref,f):
    key=(ref,f)
    if key in blob_cache:return blob_cache[key]
    batch.stdin.write((ref+':'+f+'\n').encode());batch.stdin.flush()
    head=batch.stdout.readline()
    if head.endswith(b' missing\n'):value=None
    else:
        oid,kind,size=head.split();assert kind==b'blob',head
        value=batch.stdout.read(int(size));assert batch.stdout.read(1)==b'\n'
    blob_cache[key]=value
    return value
assert git('branch','--show-current').decode().strip()==f'feature/bf-df-sync-{a.target}-20261112'
assert git('diff','--name-only',INV['tips'][a.target],'HEAD').strip()==b'', 'feature must start with the exact target tree'
scratch=HERE/f'non_tsv_{a.target}';scratch.mkdir(exist_ok=True)
cache={};recs=[];blocked=[]
def dkparse(b):
    s=b.decode('utf-8');lines=s.splitlines(keepends=True)
    pat=r'^    - key: ' if '\n  keys:\n' in s else r'^  - key: '
    starts=[i for i,x in enumerate(lines) if re.match(pat,x)]
    assert starts, 'DK entries absent'
    blocks={}
    for n,i in enumerate(starts):
        end=starts[n+1] if n+1<len(starts) else len(lines)
        blocks[lines[i].split('key: ',1)[1].strip()]=''.join(lines[i:end])
    return lines,starts,blocks
def dkmerge(base,local,remote):
    bl,bi,B=dkparse(base);ll,li,L=dkparse(local);rl,ri,R=dkparse(remote)
    added={k:v for k,v in R.items() if B.get(k)!=v};conf=[]
    for k,v in added.items():
        if L.get(k) not in (B.get(k),v,None):conf.append(k)
        if k in L and B.get(k) is None and L[k]!=v:conf.append(k)
    if conf:return None,conf
    merged=dict(L)
    for k in B.keys()-R.keys():
        if merged.get(k)==B[k]:merged.pop(k)
        else:return None,['delete-versus-modify:'+k]
    merged.update(added)
    order=[k for k in L if k in merged]+[k for k in R if k not in L]
    head=''.join(ll[:li[0]])
    if '\n  keys:\n' in local.decode():
        start=next(i for i,x in enumerate(ll) if x.strip()=='keys:')
        head=''.join(ll[:start+1])+''.join('    - '+k+'\n' for k in order)+'    values:\n'
    out=(head+''.join(merged[k] for k in order)).encode()
    return out,[]
for m in sorted([m for m in INV['mrs'] if m['iid'] in WANTED],key=lambda m:m['merged_at']):
    for f in m['files']:
        if f.startswith('gdconfig/tsv/') or f in EXCLUDE:continue
        base=show(m['base'],f);remote=show(m['merge_commit_sha'],f)
        if f not in cache:cache[f]=show(INV['tips'][a.target],f)
        local=cache[f];out=None;reason=''
        if remote==base or remote==local:out=local;reason='already-or-no-delta'
        elif local==base:out=remote;reason='source-delta'
        elif f.endswith('tableResInfo.txt'):
            B=set(base.decode().splitlines());R=set(remote.decode().splitlines());L=local.decode().splitlines()
            out=('\n'.join([s for s in L if s not in B-R]+[s for s in remote.decode().splitlines() if s not in B and s not in L])+'\n').encode();reason='whitelist-delta-union'
        elif '/DisplayKey/Display_' in f or '/DisplayKey/Path_' in f:
            out,conf=dkmerge(base,local,remote);reason='DK-three-way-union'
            if conf:reason+=' BLOCK:'+','.join(conf)
        elif base is not None and local is not None and remote is not None:
            safe=hashlib.sha256(f.encode()).hexdigest()[:16]
            tmp=[scratch/(safe+'.'+name) for name in ['local','base','remote']]
            for p,b in zip(tmp,[local,base,remote]):p.write_bytes(b)
            proc=subprocess.run(['git','merge-file','-p',*[str(p) for p in tmp]],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
            if proc.returncode==0:out=proc.stdout;reason='text-three-way'
            else:
                candidate=HERE/'code_intent'/a.target/f
                if candidate.is_file():out=candidate.read_bytes();reason='reviewed-code-candidate'
                else:
                    (scratch/(safe+'.conflict')).write_bytes(proc.stdout);reason='BLOCK three-way conflict'
        else:reason='BLOCK add/delete collision'
        if out is None and remote is not None:
            blocked.append({'iid':m['iid'],'file':f,'reason':reason})
        else:cache[f]=out
        recs.append({'iid':m['iid'],'file':f,'reason':reason})
changed={f:b for f,b in cache.items() if b!=show(INV['tips'][a.target],f)}
report={'target':a.target,'base':INV['tips'][a.target],'files':recs,'blocked':blocked,'changed_count':len(changed),'applied':False}
for f,b in changed.items():
    if b is not None:
        p=scratch/'final'/f;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
(HERE/f'non_tsv_{a.target}.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'target':a.target,'changed':len(changed),'blocked':blocked},ensure_ascii=False),flush=True)
if a.apply:
    assert not blocked,'conflicts must be reviewed before apply'
    paths=[f for f,b in changed.items() if b is not None]
    env={**os.environ,'GIT_LFS_SKIP_SMUDGE':'1'}
    subprocess.run(['git','-C',str(WT),'sparse-checkout','add','--stdin'],input=''.join('/'+f+'\n' for f in paths).encode(),env=env,check=True)
    for f,b in changed.items():
        p=WT/f
        if b is None:
            raise RuntimeError('deletion requires explicit decision:'+f)
        p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
    report['applied']=True
    (HERE/f'non_tsv_{a.target}.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('APPLIED',a.target,len(changed),flush=True)
