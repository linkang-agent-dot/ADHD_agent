from pathlib import Path
import csv, io, json, os, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8')
root=Path(__file__).parent; name=sys.argv[1]
c=json.loads((root/'context-before.json').read_text(encoding='utf-8'))['contexts'][name]
w=Path(c['worktree']); tools=Path(r'C:\ADHD_agent\KB\方法论\tools'); out=root/name
env=dict(os.environ,PYTHONUTF8='1',PYTHONIOENCODING='utf-8')
jobs=[('loss',[sys.executable,'-X','utf8',str(tools/'x3_merge_lossaudit.py'),c['base'],c['ours'],c['target'],'--repo',str(w)]),
('target-untouched',[sys.executable,'-X','utf8',str(tools/'x3_merge_untouched_rows_check.py'),'--repo',str(w),'--base',c['base'],'--ours',c['ours'],'--target',c['target'],'--rev','WORKTREE']),
('ours-untouched',[sys.executable,'-X','utf8',str(tools/'x3_merge_untouched_rows_check.py'),'--repo',str(w),'--base',c['base'],'--ours',c['target'],'--target',c['ours'],'--rev','WORKTREE']),
('i18n-override',[sys.executable,'-X','utf8',str(w/'gdconfig/scripts/i18n_check.py'),'override'])]
results=[]
for label,cmd in jobs:
    with (out/(label+'.log')).open('w',encoding='utf-8') as f:
        p=subprocess.run(cmd,cwd=w,env=env,stdout=f,stderr=subprocess.STDOUT)
    results.append({'check':label,'exit':p.returncode})
    print(label,p.returncode,flush=True)
def load(ref):
    rel='gdconfig/tsv/i18n/Text__Text.tsv'
    data=(w/rel).read_text(encoding='utf-8') if ref=='WORKTREE' else subprocess.check_output(['git','-C',str(w),'show',ref+':'+rel]).decode()
    rows=list(csv.reader(io.StringIO(data),delimiter='\t'))
    assert rows[0][3:19]==['cn','en','sp','fr','id','de','kr','zh','ru','ua','jp','it','pl','po','tr','th']
    result={}
    for r in rows[1:]:
        if r and r[0]:
            for k in r[0].split('|'): result[k]=tuple((r+['']*19)[3:19])
    return result
b,o,t,m=[load(r) for r in (c['base'],c['ours'],c['target'],'WORKTREE')]
loss={label:[k for k,v in side.items() if b.get(k)!=v and m.get(k)!=v] for label,side in [('ours',o),('target',t)]}
assert not any(loss.values()),loss
(out/'i18n-key-audit.json').write_text(json.dumps({'base_keys':len(b),'ours_keys':len(o),'target_keys':len(t),'merged_keys':len(m),'languages':16,'changed_payload_losses':loss},ensure_ascii=False,indent=2),encoding='utf-8')
(out/'worktree-audits.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
assert all(r['exit']==0 for r in results),results
print('ALL worktree audits passed; changed i18n payloads preserved both directions')
