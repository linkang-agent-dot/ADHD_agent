from pathlib import Path
import subprocess,sys,os,json,datetime,hashlib,re
WT=Path(r'D:/X3Worktrees/bf3733-merged-df11-20261103');OUT=Path(__file__).parent
plan=json.loads((OUT/'apply_plan.json').read_text(encoding='utf-8'))
assert subprocess.check_output(['git','-C',str(WT),'rev-parse','HEAD']).decode().strip()==plan['base']
assert not subprocess.check_output(['git','-C',str(WT),'status','--porcelain']).strip(), 'Export requires clean merged WT'
hashes={n:hashlib.sha256((WT/'gdconfig/tsv'/n).read_bytes()).hexdigest() for n in plan['tables']}
assert all(hashes[n]==v['sha256_after'] for n,v in plan['tables'].items())
env=os.environ.copy();env.update(PYTHONIOENCODING='utf-8',X3_CLIENT_ROOT=str(WT/'client'),CLIENT_PATH=str(WT/'client'))
cmd=[sys.executable,'-X','utf8','ExportTable.py'];cwd=WT/'gdconfig/Tools/table_exporter'
started=datetime.datetime.now().astimezone().isoformat();log=OUT/'ExportTable.log'
with log.open('w',encoding='utf-8') as f:p=subprocess.run(cmd,cwd=cwd,env=env,stdout=f,stderr=subprocess.STDOUT)
text=log.read_text(encoding='utf-8',errors='replace');lines=text.splitlines()
warnings=[x for x in lines if 'warning:' in x.lower() or 'WARN:' in x]
errors=[x for x in lines if re.search(r'Traceback|\w+Error:|\[ERROR\]|^ERROR\b|error:',x)]
signatures={x:x in text for x in ['protoc 编译成功','generate localization bytes success','MD5 values generated']}
unchanged=all(hashlib.sha256((WT/'gdconfig/tsv'/n).read_bytes()).hexdigest()==v for n,v in hashes.items())
d={'started_at':started,'finished_at':datetime.datetime.now().astimezone().isoformat(),'command':cmd,'cwd':str(cwd),'worktree':str(WT),'base_commit':plan['base'],'branch':plan['branch'],'source_sha256':hashes,'exit_code':p.returncode,'errors':errors,'warning_count':len(warnings),'warning_examples':warnings[:4]+warnings[-6:],'signatures':signatures,'sources_unchanged':unchanged,'log':str(log),'shared_written':False,'jenkins_triggered':False}
(OUT/'export_result.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:d[k] for k in ['exit_code','errors','warning_count','signatures','sources_unchanged','log']},ensure_ascii=False))
assert p.returncode==0 and not errors and all(signatures.values()) and unchanged
