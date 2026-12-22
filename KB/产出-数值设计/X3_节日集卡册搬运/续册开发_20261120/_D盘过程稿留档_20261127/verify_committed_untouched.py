from pathlib import Path
import json,subprocess,sys
root=Path(__file__).parent;contexts=json.loads((root/'context-before.json').read_text(encoding='utf-8'))['contexts']
tool=Path(r'C:\ADHD_agent\KB\方法论\tools\x3_merge_untouched_rows_check.py')
for name,c in contexts.items():
    merged=json.loads((root/name/'commit-receipt.json').read_text(encoding='utf-8'))['head']
    for label,ours,target in [('target',c['ours'],c['target']),('ours',c['target'],c['ours'])]:
        args=[sys.executable,'-X','utf8',str(tool),'--repo',c['worktree'],'--base',c['base'],'--ours',ours,'--target',target,'--rev',merged]
        with (root/name/('committed-'+label+'-untouched.log')).open('w',encoding='utf-8') as f:p=subprocess.run(args,stdout=f,stderr=subprocess.STDOUT)
        assert p.returncode==0,(name,label)
        print(name,label,'committed object verification0',flush=True)
