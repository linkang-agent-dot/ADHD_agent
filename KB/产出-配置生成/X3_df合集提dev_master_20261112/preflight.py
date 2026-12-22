import json, subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
REPO=r'C:\x3-project'
T=Path(r'C:\ADHD_agent\KB\方法论\tools')
inventory=json.loads((HERE/'source_mrs.json').read_text(encoding='utf-8'))
def run(*args):return subprocess.run(['git','-C',REPO,*args],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
def blob(ref,path):
    p=run('rev-parse',ref+':'+path)
    return p.stdout.decode().strip() if p.returncode==0 else None
result={}
for target in ['dev','master']:
    wanted={5441,5450,5451,5465,5350,5327,5471,5466,5478,5479}
    entries=[]
    for m in inventory['mrs']:
        if m['iid'] not in wanted:continue
        files=m['files'];tsv=[p for p in files if p.startswith('gdconfig/tsv/') and p.endswith('.tsv')]
        status=[]
        for p in files:
            if p in tsv:continue
            b,h,d=[blob(r,p) for r in [m['base'],m['merge_commit_sha'],inventory['tips'][target]]]
            s='already' if d==h else 'base' if d==b else 'diverged'
            status.append({'file':p,'status':s,'base_blob':b,'source_blob':h,'target_blob':d})
        log=HERE/f"baseline_{target}_{m['iid']}.log"
        exitcode=None
        if tsv:
            args=['python',str(T/'x3_row_sync_baseline_check.py'),'--repo',REPO,'--base',m['base'],'--head',m['merge_commit_sha'],'--dst',inventory['tips'][target],'--files',*tsv]
            with log.open('w',encoding='utf-8') as f:proc=subprocess.run(args,stdout=f,stderr=subprocess.STDOUT)
            exitcode=proc.returncode
        e={'iid':m['iid'],'base':m['base'],'head':m['merge_commit_sha'],'tsv':tsv,'baseline_exit':exitcode,'baseline_log':str(log),'other_files':status}
        entries.append(e)
        print(target,m['iid'],'tsv_exit',exitcode,'other', {s:sum(x['status']==s for x in status) for s in ['base','already','diverged']},flush=True)
    result[target]=entries
    (HERE/'preflight.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('done',flush=True)
