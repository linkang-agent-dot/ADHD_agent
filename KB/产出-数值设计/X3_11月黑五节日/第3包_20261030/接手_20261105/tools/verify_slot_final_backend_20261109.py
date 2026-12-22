from pathlib import Path
import subprocess,json,os,sys,concurrent.futures,datetime
R=Path(__file__).resolve().parents[1];O=R/'MR5230解冲突_20261109';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');T=Path('C:/ADHD_agent/KB/方法论/tools');m=json.loads((O/'最终候选.json').read_text(encoding='utf-8'));env=dict(os.environ,GIT_OPTIONAL_LOCKS='0',X3_SLOT_REPLAY_WT=str(W))
def run(name,cmd,cwd):
 log=O/(name+'.log');assert not log.exists()
 with log.open('wb') as f:p=subprocess.run(cmd,cwd=cwd,env=env,stdout=f,stderr=subprocess.STDOUT)
 print(name,p.returncode,flush=True);return {'check':name,'command':cmd,'cwd':str(cwd),'exit':p.returncode,'log':str(log)}
def build():
 rows=[]
 for name in ['CenterServer.Hotfix','GameServer.Hotfix','MapServer.Hotfix']:
  r=run('最终编译_'+name,['dotnet','build',name+'/'+name+'.csproj','--nologo','-v:minimal'],W/'server');rows.append(r)
  if r['exit']:return rows
 rows.append(run('撤券后老虎机单测',['dotnet','test','Tests.SlotMachine/Tests.SlotMachine.csproj','--nologo','-v:minimal','--logger','trx;LogFileName=slot_without_coupon.trx','--results-directory',str(O/'tests')],W/'server'));return rows
def export():return run('最终完整ExportTable',['python','-X','utf8',str(R/'tools/run_official_export.py'),'mr5230_latest_nocoupon_20261109'],W)
def static():return run('最终官方静态检查',['python','-X','utf8','gdconfig/scripts/pre_push_check.py','--dry-run',m['audit_candidate_commit'],m['parents'][1]],W)
def loss():return run('最终L1双向丢行',['python','-X','utf8',str(T/'x3_merge_lossaudit.py'),'3cc61def0df120be16d53b48fe50c54344d50e94',*m['parents'],'--repo',str(W)],W)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
 jobs={pool.submit(f):name for f,name in [(build,'build'),(export,'export'),(static,'static'),(loss,'loss')]};result={}
 for job in concurrent.futures.as_completed(jobs):
  name=jobs[job];result[name]=job.result();(O/'最终后端与导表回执.json').write_text(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'candidate_tree':m['tree'],'checks':result},ensure_ascii=False,indent=2),encoding='utf-8')
assert result['export']['exit']==0 and result['static']['exit']==0 and all(r['exit']==0 for r in result['build']),'Read actual failure logs before commit/push'
print('FINAL_BACKEND_EXPORT_STATIC_PASS; L1 expected coupon deletion requires explicit classification',flush=True)
