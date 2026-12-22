import argparse,collections,hashlib,json,os,re,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent/'CardBookDailyPack_单文件同步';inv=json.loads((HERE/'inventory.json').read_text(encoding='utf-8'))
ap=argparse.ArgumentParser();ap.add_argument('target',choices=['dev','master']);t=ap.parse_args().target
wt=Path(fr'D:\x3p-wt-cardbook-daily-{t}-20261112');branch=f'fix/cardbook-daily-df-{t}-20261112';base=inv['refs'][t]
env={**os.environ,'GIT_LFS_SKIP_SMUDGE':'1','PYTHONUTF8':'1','TMP':r'D:\X3Export\bf-bundle-hook-temp','TEMP':r'D:\X3Export\bf-bundle-hook-temp'}
def git(*args):return subprocess.check_output(['git','-C',str(wt),*args],env=env).decode().strip()
assert not wt.exists()
subprocess.run(['git','-C',r'C:\x3-project','worktree','add','--no-checkout','-b',branch,str(wt),base],check=True,env=env)
subprocess.run(['git','-C',str(wt),'config','--worktree','core.sparseCheckout','true'],check=True)
patterns=['/.gitattributes','/.gitmodules','/AGENTS.md','/.githooks/','/.agents/skills/displaykey/','/scripts/','/gdconfig/scripts/','/gdconfig/.gitattributes','/gdconfig/tsv/i18n/Text__Text.tsv','/client/Assets/Scripts/','/client/Assets/csc.rsp']
subprocess.run(['git','-C',str(wt),'sparse-checkout','set','--no-cone','--stdin'],input=('\n'.join(patterns)+'\n').encode(),check=True,env=env)
subprocess.run(['git','-C',str(wt),'checkout',branch],check=True,env=env)
assert git('branch','--show-current')==branch and not git('status','--porcelain')
source=(HERE/'source_UICardBookDailyPack.cs').read_bytes();dst=wt/inv['file']
assert git('rev-parse','HEAD:'+inv['file'])==inv['objects'][t][inv['file']]
dst.write_bytes(source);assert hashlib.sha256(dst.read_bytes()).hexdigest()==inv['source_sha256']
assert git('diff','--name-only').splitlines()==[inv['file']]
out=Path(fr'D:\X3Export\cardbook-daily-df-sync-{t}-20261112\client_build');assert not out.exists()
cmd=[sys.executable,r'C:\ADHD_agent\KB\方法论\tools\x3_client_offline_compile.py','--root',str(wt),'--out',str(out)]
proc=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=env);output=proc.stdout.decode('utf-8','replace')
(HERE/f'{t}_compile_wrapper.log').write_text(output,encoding='utf-8')
assert proc.returncode==0,output[-5000:]
summary=json.loads(next(x for x in output.splitlines() if x.startswith('{')));assert summary['errors']==0
text=Path(summary['log']).read_text(encoding='utf-8');counts=collections.Counter(re.findall(r'\bwarning\s+([A-Z]+\d+)',text))
summary.update(target=t,wt=str(wt),branch=branch,base=base,command=cmd,cwd=str(wt),process_exit=proc.returncode,warnings_total=sum(counts.values()),warning_codes=dict(counts),source_blob=inv['objects']['dev_festival'][inv['file']],source_sha256=inv['source_sha256'],only_changed_file=inv['file'])
(HERE/f'{t}_compile_receipt.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(summary,ensure_ascii=False),flush=True)
