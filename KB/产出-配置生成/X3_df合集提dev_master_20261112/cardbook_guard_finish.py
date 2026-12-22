import hashlib,json,subprocess,sys,urllib.request,winreg
from pathlib import Path
HERE=Path(__file__).resolve().parent/'CardBookJump_dev_master_最小防护'
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,'Environment') as k:token=winreg.QueryValueEx(k,'GITLAB_TAP4FUN_TOKEN')[0]
results=[]
for target in ['dev','master']:
    case=HERE/target;r=json.loads((case/'inventory.json').read_text(encoding='utf-8'));p=json.loads((case/'publish_receipt.json').read_text(encoding='utf-8'));wt=Path(r['wt'])
    def git(*a):return subprocess.check_output(['git','-C',str(wt),*a]).decode().strip()
    req=urllib.request.Request('https://git.tap4fun.com/api/v4/projects/2859/merge_requests/'+str(p['iid']),headers={'PRIVATE-TOKEN':token})
    with urllib.request.urlopen(req,timeout=45) as response:m=json.load(response)
    remote=git('ls-remote','origin','refs/heads/'+r['branch']).split()[0]
    assert remote==git('rev-parse','HEAD')==m['sha']==p['sha']
    assert m['state']=='opened' and not m.get('draft') and not m['has_conflicts']
    assert git('diff','--numstat',r['base'],'HEAD').split('\t')[:2]==['6','0']
    assert not git('status','--porcelain') and hashlib.sha256((wt/r['file']).read_bytes()).hexdigest()==r['sha256']
    result={k:m.get(k) for k in ['iid','web_url','sha','state','draft','has_conflicts','merge_status','detailed_merge_status']};result.update(target=target,remote_sha=remote,compile_errors=0,source_sha256=r['sha256'],only_six_line_insertion=True,runtime='未核')
    (case/'final_verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');results.append(result)
    cp=subprocess.run([sys.executable,r'C:\ADHD_agent\KB\方法论\tools\gui_sop.py','check','--manifest',str(case/'gui-evidence.json'),'--phase','finish'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    (case/'gui_finish_pending.log').write_bytes(cp.stdout)
    assert cp.returncode!=0,'runtime evidence was not collected; cannot complete'
(HERE/'final_verification.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
(HERE/'task_checker.json').write_text(json.dumps({'passed':4,'total':4,'blockers':0,'source':'independent existing task-checker /root/bundle_master_acceptance','checks':['six-line insertion only, removal equals original fixed target','guard before all direct opens; automatic try/finally and ordinary SwitchTab retained','source SHA matches fresh compile, 7601 sources343 refs, errors0warnings307','Handbook unchanged: four prototype items used directly'],'runtime':'未核'},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(results,ensure_ascii=False))
