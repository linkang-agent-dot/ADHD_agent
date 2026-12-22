from pathlib import Path
import sys,subprocess,os,json,datetime,re,hashlib
W=Path(r"D:\X3Worktrees\bf-wave2-audit-20261103");O=Path(__file__).parent
cmd=[sys.executable,"-X","utf8","ExportTable.py"];cwd=W/"gdconfig/Tools/table_exporter"
env=os.environ.copy();env['X3_CLIENT_ROOT']=str(W/'client');env['CLIENT_PATH']=str(W/'client')
plan=json.loads((O/'apply_plan.json').read_text(encoding='utf-8'));hashes={k:hashlib.sha256((W/'gdconfig/tsv'/k).read_bytes()).hexdigest() for k in plan['tables']}
assert all(hashes[k]==v['sha256_after'] for k,v in plan['tables'].items())
start=datetime.datetime.now().astimezone().isoformat()
with (O/'ExportTable.log').open('wb') as log:r=subprocess.run(cmd,cwd=cwd,env=env,stdout=log,stderr=subprocess.STDOUT)
s=(O/'ExportTable.log').read_text(encoding='utf-8-sig',errors='replace');warnings=[x for x in s.splitlines() if re.search(r'\bwarn(?:ing)?\b|警告',x,re.I)];errors=[x for x in s.splitlines() if re.search(r'\bERROR\b|Traceback \(most recent|^Exception:',x,re.I)]
d={'command':cmd,'cwd':str(cwd),'wt':str(W),'source_base':plan['base'],'branch':plan['branch'],'source_tsv_sha256':hashes,'start':start,'end':datetime.datetime.now().astimezone().isoformat(),'exit_code':r.returncode,'errors':errors,'warnings_count':len(warnings),'warnings':warnings,'signatures':{k:k in s for k in ['protoc 编译成功','generate localization bytes success','MD5 values generated']},'log':str(O/'ExportTable.log'),'shared_written':False}
(O/'export_result.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in d.items() if k!='warnings'},ensure_ascii=False));sys.exit(r.returncode)
