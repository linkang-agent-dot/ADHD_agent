"""Fixed-parent official post-merge audit; read-only jobs run in parallel."""
from pathlib import Path
import subprocess,os,json,sys,concurrent.futures
R=Path(__file__).resolve().parents[1];O=R/'MR5230解冲突_20261109';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');T=Path('C:/ADHD_agent/KB/方法论/tools');env=dict(os.environ,GIT_OPTIONAL_LOCKS='0')
label,sha=sys.argv[1:];git=lambda *a:subprocess.check_output(['git','-C',str(W),*a],env=env).decode().strip();parents=git('show','-s','--format=%P',sha).split();assert len(parents)==2;base=git('merge-base',*parents)
jobs=[('L2值级',[str(T/'x3_merge_valueaudit.py'),sha,'--repo',str(W)]),('L3串列',[str(T/'x3_merge_serial_scan.py'),*parents,sha,'--repo',str(W)]),('L4撞号_Pack',[str(T/'x3_merge_id_collide.py'),'2026-11-09',sha,'--repo',str(W)]),('目标未改行',[str(T/'x3_merge_untouched_rows_check.py'),'--repo',str(W),'--base',base,'--ours',parents[0],'--target',parents[1],'--rev',sha]),('i18n我方',[str(T/'x3_i18n_key_diff.py'),parents[0],sha,'--repo',str(W)]),('i18n目标',[str(T/'x3_i18n_key_diff.py'),parents[1],sha,'--repo',str(W)])]
def run(job):
 name,args=job;p=subprocess.run(['python','-X','utf8',*args],cwd=W,capture_output=True,env=env);out=O/(label+'_'+name+'.log');out.write_bytes(p.stdout+p.stderr);print(label,name,p.returncode,flush=True);return {'check':name,'exit':p.returncode,'log':str(out)}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:rows=list(pool.map(run,jobs))
(O/(label+'_提交后审计.json')).write_text(json.dumps({'commit':sha,'base':base,'parents':parents,'checks':rows},ensure_ascii=False,indent=2),encoding='utf-8');assert all(r['exit']==0 for r in rows),'Review failed audit logs before continuing'
