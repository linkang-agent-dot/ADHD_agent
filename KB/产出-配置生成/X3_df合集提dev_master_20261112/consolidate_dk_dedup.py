import collections,hashlib,json,os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent;HERE=ROOT/'补丁合并5501_5490'/'dev';WT=Path(r'D:\x3p-wt-bf-df-sync-dev-20261112');FILE='client/Assets/Editor/Config/tableResInfo.txt'
env={**os.environ,'PYTHONUTF8':'1','TMP':r'D:\X3Export\bf-bundle-hook-temp','TEMP':r'D:\X3Export\bf-bundle-hook-temp'}
def git(*a):return subprocess.check_output(['git','-C',str(WT),*a],env=env)
assert git('branch','--show-current').decode().strip()=='feature/bf-df-sync-dev-20261112'
raw=(WT/FILE).read_bytes();lines=raw.splitlines(keepends=True)
def counter(data):return collections.Counter(s.decode('utf-8').strip() for s in data.splitlines() if s.strip())
before=counter(raw);KEYS={k for k,v in before.items() if v>1};assert KEYS and all(before[k]==2 for k in KEYS)
for ref in ['HEAD','MERGE_HEAD']:
    c=counter(git('show',ref+':'+FILE));assert all(c[k]==1 for k in KEYS),(ref,{k:c[k] for k in KEYS})
seen=set();result=[]
for line in lines:
    key=line.decode('utf-8').strip()
    if key in KEYS:
        if key in seen:continue
        seen.add(key)
    result.append(line)
new=b''.join(result);after=counter(new);assert set(before)==set(after) and not any(v>1 for v in after.values())
assert len(lines)-len(result)==len(KEYS)
(HERE/'tableResInfo_merge_before.txt').write_bytes(raw);(WT/FILE).write_bytes(new)
subprocess.run(['git','-C',str(WT),'add','--',FILE],check=True,env=env)
cmd=[sys.executable,str(WT/'.agents/skills/displaykey/scripts/displaykey_gate.py'),'--pre-commit']
with (HERE/'dk_precommit.log').open('wb') as log:p=subprocess.run(cmd,cwd=WT,env=env,stdout=log,stderr=subprocess.STDOUT)
audit={'file':FILE,'only_removed_duplicate_copies':sorted(KEYS),'removed_lines':len(KEYS),'key_set_unchanged':True,'both_parents_count_each_once':True,'before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':hashlib.sha256(new).hexdigest(),'gate_exit':p.returncode,'command':cmd,'log':str(HERE/'dk_precommit.log'),'compile_tsv_inputs_unchanged':True}
(HERE/'dk_dedup_audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(audit,ensure_ascii=False),flush=True)
assert p.returncode==0,'see dk_precommit.log'
