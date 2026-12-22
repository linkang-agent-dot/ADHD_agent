"""同MR同步最新df的两侧值级守恒：以目标为底，仅套本功能delta，比较实际合并结果。"""
from pathlib import Path
import csv,io,json,subprocess

ROOT=Path(r'D:\x3p-wt-daily-recharge-df-20261112')
HERE=Path(__file__).resolve().parent
BASE='892730d087aa2f88c06da8e631cf0bbef1e44673'
OURS='6a611b14776dfeb40c53c9e71fe550a4ccebf93f'
TARGET='1454e79a95b8bfdb7fd1311e6615ade6bd2c1b07'
def git(*args):return subprocess.check_output(['git','-C',str(ROOT),*args])
def read(ref,path):
    raw=(ROOT/path).read_bytes() if ref=='WORKTREE' else git('show',ref+':'+path)
    rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
    is_text=path.endswith('i18n/Text__Text.tsv')
    start=4 if is_text else 6
    data={}
    for row in rows[start:]:
        if not row or not row[0]:continue
        vals=row[1:]
        while vals and vals[-1]=='':vals.pop()
        keys=row[0].split('|') if is_text else [row[0]]
        for key in keys:data[key]=vals
    return rows[:start],data
paths=set()
for ref in (OURS,TARGET):
    paths.update(git('diff','--name-only',BASE,ref,'--','gdconfig/tsv').decode().splitlines())
results=[]
for path in sorted(paths):
    bh,b=read(BASE,path);oh,o=read(OURS,path);th,t=read(TARGET,path);mh,m=read('WORKTREE',path)
    assert mh==th,path+' target header not preserved'
    assert oh==bh,path+' source unexpectedly changed schema'
    changed={key for key in b.keys()|o.keys() if b.get(key)!=o.get(key)}
    expected=t.copy()
    for key in changed:
        assert t.get(key) in (b.get(key),o.get(key)),(path,key,'both sides changed same key incompatibly')
        if key in o:expected[key]=o[key]
        else:expected.pop(key,None)
    missing=sorted(expected.keys()-m.keys());excess=sorted(m.keys()-expected.keys())
    changed_values=[key for key in expected.keys()&m.keys() if expected[key]!=m[key]]
    assert not missing and not excess and not changed_values,(path,missing[:4],excess[:4],changed_values[:4])
    results.append({'table':path,'our_delta_keys':len(changed),'target_keys':len(t),'merged_keys':len(m),'missing':0,'excess':0,'wrong_values':0})
    del b,o,t,m,expected
# 除我们的11个文件外，结果必须与固定目标完全相同，防公共资源/代码被回退。
owned=set(git('diff','--name-only',BASE,OURS).decode().splitlines())
changed_target=set(git('diff','--name-only',TARGET,'--').decode().splitlines())
assert changed_target<=owned,sorted(changed_target-owned)
result={'passed':True,'base':BASE,'ours':OURS,'target':TARGET,'tables':results,'target_values_lost':0,'our_values_lost':0,'unexpected_files_changed_against_target':[],'own_files_against_target':sorted(changed_target)}
(HERE/'同MR同步最新df_两侧值级守恒.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
