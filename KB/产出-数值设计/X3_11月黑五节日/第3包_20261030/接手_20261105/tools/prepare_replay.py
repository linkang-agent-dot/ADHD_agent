"""Plan-only three-way replay. Never changes the target worktree in this phase."""
import csv, hashlib, io, json, subprocess, os
from collections import Counter
from pathlib import Path
ROOT=Path(os.environ.get('X3_SLOT_REPLAY_EVIDENCE',str(Path(__file__).resolve().parents[1])))
ROOT.mkdir(parents=True,exist_ok=True)
REPO='C:/x3-project'
SRC='298edf4a5bf5204d938fb571eff1df62ea8fbc51'
DST=os.environ.get('X3_SLOT_REPLAY_TARGET','b85739b275aa1b8c5e607b1b9010163fd7f163e5')
def run(*args):
    return subprocess.run(['git','-C',REPO,*args],capture_output=True)
BASE=run('merge-base',SRC,DST).stdout.decode().strip()
BLOB_CACHE={}
def blob(ref,p):
    if (ref,p) in BLOB_CACHE:return BLOB_CACHE[ref,p]
    q=run('show',f'{ref}:{p}')
    return q.stdout if q.returncode==0 else None
def rows(b):
    rs=list(csv.reader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t'))
    # Physical first-column ID dictionaries preserve source row bytes in row_sync.
    header=rs[:6]
    data=rs[6:]
    keys=[r[0] for r in data if r and r[0]]
    return header,{r[0]:r for r in data if r and r[0]},[k for k,v in Counter(keys).items() if v>1]
paths=run('diff','--name-only',f'{DST}...{SRC}').stdout.decode().splitlines()
queries=[(ref,p) for p in paths for ref in [BASE,SRC,DST]]
batch=subprocess.run(['git','-C',REPO,'cat-file','--batch'],input=('\n'.join(f'{ref}:{p}' for ref,p in queries)+'\n').encode(),capture_output=True,check=True).stdout
offset=0
for key in queries:
    end=batch.index(b'\n',offset);header=batch[offset:end].split();offset=end+1
    if header[-1]==b'missing':BLOB_CACHE[key]=None;continue
    size=int(header[2]);BLOB_CACHE[key]=batch[offset:offset+size];offset+=size+1
plan=[]
for p in paths:
    b,s,d=blob(BASE,p),blob(SRC,p),blob(DST,p)
    row={'path':p,'source_sha256':hashlib.sha256(s).hexdigest() if s else None,
         'target_sha256':hashlib.sha256(d).hexdigest() if d else None}
    if p.endswith('VersionControl.cs') or p.endswith('AllTableDataMd5.txt') or '/ProtoGen/' in p:
        row['action']='exclude_generated'
    elif d==s:row['action']='already_equal'
    elif p.endswith('.tsv'):
        if d is None and b is None:row['action']='new_tsv'
        elif s is None:row['action']='review_source_deletion'
        else:
            bh,br,bd=rows(b);sh,sr,sd=rows(s);dh,dr,dd=rows(d)
            changed=[k for k in set(br)|set(sr) if br.get(k)!=sr.get(k)]
            conflicts=[k for k in changed if dr.get(k) not in (br.get(k),sr.get(k))]
            row.update(changed_keys=sorted(changed),conflicts=sorted(conflicts),
                       source_duplicate_keys=sd,target_duplicate_keys=dd,
                       schema_source_equals_target=(sh==dh),schema_source_equals_base=(sh==bh))
            row['action']='row_sync' if not conflicts and sh==dh and not sd and not dd else 'review_tsv'
    elif d==b:row['action']='copy_source'
    elif s==b:row['action']='keep_target'
    else:
        row['action']='threeway'
        folder=ROOT/'replay_inputs'/p
        folder.parent.mkdir(parents=True,exist_ok=True)
        files=[]
        for suffix,content in [('target',d),('base',b),('source',s)]:
            f=Path(str(folder)+'.'+suffix);f.write_bytes((content or b'').replace(b'\r\n',b'\n'));files.append(f)
        m=run('merge-file','-p',*[str(f) for f in files])
        merged=Path(str(folder)+'.merged');merged.write_bytes(m.stdout)
        row['merge_exit']=m.returncode;row['merged_path']=str(merged)
        if m.returncode:row['action']='review_conflict'
    plan.append(row)
result={'repo':REPO,'source':SRC,'target':DST,'merge_base':BASE,'files':plan}
(ROOT/'replay_plan.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'base':BASE,'counts':dict(Counter(r['action'] for r in plan)),
    'needs_review':[{'path':r['path'],'action':r['action'],'conflicts':len(r.get('conflicts',[])),'duplicate_key_count':len(r.get('source_duplicate_keys',[]))} for r in plan if r['action'].startswith('review')],
    'threeway':[r['path'] for r in plan if r['action']=='threeway']},ensure_ascii=False,indent=2))
