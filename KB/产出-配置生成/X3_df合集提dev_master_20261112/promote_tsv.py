"""Apply baseline-safe source rows using the official row sync. !5466 needs separate field reconciliation."""
import argparse, json, subprocess, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
INV=json.loads((HERE/'source_mrs.json').read_text(encoding='utf-8'))
ap=argparse.ArgumentParser();ap.add_argument('target',choices=['dev','master']);a=ap.parse_args()
WT=Path(fr'D:\x3p-wt-bf-df-sync-{a.target}-20261112')
TOOL=Path(r'C:\ADHD_agent\KB\方法论\tools\x3_row_sync_branch.py')
def git(*args):return subprocess.check_output(['git','-C',str(WT),*args])
assert git('branch','--show-current').decode().strip()==f'feature/bf-df-sync-{a.target}-20261112'
result=[]
for m in sorted([m for m in INV['mrs'] if m['iid'] in {5450,5350,5327,5478}],key=lambda m:m['merged_at']):
    files=[f for f in m['files'] if f.startswith('gdconfig/tsv/') and f.endswith('.tsv')]
    for f in files:
        B={x.split(b'\t',1)[0]:x for x in git('show',m['base']+':'+f).split(b'\n') if x}
        H={x.split(b'\t',1)[0]:x for x in git('show',m['merge_commit_sha']+':'+f).split(b'\n') if x}
        D={x.split(b'\t',1)[0]:x for x in (WT/f).read_bytes().split(b'\n') if x}
        changed={k for k in B.keys()|H.keys() if B.get(k)!=H.get(k)}
        bad=[k for k in changed if D.get(k) not in [B.get(k),H.get(k)]]
        assert not bad,(m['iid'],f,bad[:10])
    args=[sys.executable,str(TOOL),'--src-repo',str(WT),'--base',m['base'],'--head',m['merge_commit_sha'],'--dst-repo',str(WT),'--files',*files]
    for dry in [True,False]:
        log=HERE/f"rowsync_{a.target}_{m['iid']}_{'dry' if dry else 'apply'}.log"
        with log.open('w',encoding='utf-8') as out:p=subprocess.run(args+(['--dry-run'] if dry else []),stdout=out,stderr=subprocess.STDOUT)
        assert p.returncode==0,(m['iid'],str(log),p.returncode)
        print(a.target,m['iid'],'dry' if dry else 'apply','exit0',flush=True)
        result.append({'iid':m['iid'],'dry':dry,'exit':0,'log':str(log),'files':files})
    (HERE/f'rowsync_{a.target}.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
