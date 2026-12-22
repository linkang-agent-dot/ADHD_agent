"""Frozen cell/key decisions; all unresolved same-member conflicts stop."""
import csv, hashlib, io, json, re, subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parent
WT=Path(r'D:\X3Worktrees\df11-split-full-20261105')
BASE='1d1fd3e9ed1d0f8844dc93095a203d39fab01926'
DEV='f17fbe42aab0c105013d9a817b5788040f4fb4df'
SRC='f32baeb0b1d5461a36b515cbfd4b76796fe02d2d'
def git(*args): return subprocess.check_output(['git','-C',str(WT),*args])
assert git('rev-parse','HEAD').decode().strip()==DEV
assert git('rev-parse','MERGE_HEAD').decode().strip()==SRC
receipts=[]
def rows(ref,path):
    return list(csv.reader(io.StringIO(git('show',ref+':'+path).decode('utf-8-sig')),delimiter='\t'))
ao='gdconfig/tsv/ActvOnline__ActvOnline.tsv'
versions={ref:rows(ref,ao) for ref in (BASE,DEV,SRC)}
col=next(r for r in versions[DEV] if 'RechargePointPackWhitelist' in r).index('RechargePointPackWhitelist')
current=(WT/ao).read_bytes(); lines=current.decode('utf-8-sig').splitlines(keepends=True)
assert not (ROOT/'ActvOnline.before.tsv').exists()
(ROOT/'ActvOnline.before.tsv').write_bytes(current)
for key in map(str,range(100652,100657)):
    values={ref:next(r for r in rr if r and r[0]==key)[col].split('|') for ref,rr in versions.items()}
    union=list(dict.fromkeys(values[DEV]+values[SRC]+values[BASE]))
    assert set(map(str,range(208511,208526))).issubset(union)
    idx=next(i for i,s in enumerate(lines) if s.startswith(key+'\t'))
    ending='\r\n' if lines[idx].endswith('\r\n') else '\n'
    fields=lines[idx].rstrip('\r\n').split('\t');fields[col]='|'.join(union)
    lines[idx]='\t'.join(fields)+ending
    receipts.append({'table':'ActvOnline','row':key,'field':'RechargePointPackWhitelist','base':len(values[BASE]),'dev':len(values[DEV]),'source':len(values[SRC]),'union':len(union),'lost':0})
(WT/ao).write_bytes(''.join(lines).encode('utf-8'))
git('add','--',ao)

def blocks(raw):
    text=raw.decode('utf-8-sig');mm=list(re.finditer(r'(?m)^  - key: ([^\r\n]+)\r?\n',text));assert mm
    result={}
    for i,m in enumerate(mm):
        assert m[1] not in result
        result[m[1]]=text[m.start():mm[i+1].start() if i+1<len(mm) else len(text)]
    return text[:mm[0].start()],result
for name in ('Activity','Item','Model'):
    rel=f'client/Assets/Editor/Config/DisplayKey/Display_{name}.asset'
    versions={ref:blocks(git('show',ref+':'+rel)) for ref in (BASE,DEV,SRC)}
    b,d,s=[versions[ref][1] for ref in (BASE,DEV,SRC)]
    chosen={}
    for key in b.keys()|d.keys()|s.keys():
        bv,dv,sv=[m.get(key) for m in (b,d,s)]
        if sv==bv: value=dv
        elif dv==bv: value=sv
        elif sv==dv: value=sv
        else: raise RuntimeError('same-key conflict: '+name+'/'+key)
        if value is not None: chosen[key]=value
    order=list(dict.fromkeys([*d,*s]));result=versions[DEV][0]+''.join(chosen[k] for k in order if k in chosen)
    assert blocks(result.encode())[1]==chosen
    (ROOT/f'Display_{name}.conflict_before.txt').write_bytes((WT/rel).read_bytes())
    (WT/rel).write_bytes(result.encode('utf-8'));git('add','--',rel)
    receipts.append({'DK':name,'base':len(b),'dev':len(d),'source':len(s),'result':len(chosen),'same_key_conflicts':0})

# Preserve already-approved !5037 split; verify each removed duplicate first.
rel='gdconfig/tsv/ActvTask__ActvTask.tsv';raw=(WT/rel).read_bytes();rr=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
hdr=next(r for r in rr if 'ContentID' in r and 'ID' in r)
data={r[0]:r for r in rr if r and r[0].isdigit()};ignore={hdr.index(x) for x in ('ID','ContentID','Parameter1')}
for old,new in zip(range(62911,62915),range(63311,63315)):
    a,b=data[str(old)],data[str(new)]
    assert all(x==y for i,(x,y) in enumerate(zip(a,b)) if i not in ignore)
    receipts.append({'removed_duplicate':old,'preserved_task':new,'reward':b[hdr.index('Reward')]})
remove={str(i) for i in range(62911,62915)}
lines=raw.decode('utf-8-sig').splitlines(keepends=True)
(ROOT/'ActvTask.before.tsv').write_bytes(raw)
(WT/rel).write_bytes(''.join(s for s in lines if s.split('\t',1)[0] not in remove).encode('utf-8'));git('add','--',rel)
(ROOT/'full_resolution_receipt.json').write_text(json.dumps(receipts,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(receipts,ensure_ascii=False,indent=2))
