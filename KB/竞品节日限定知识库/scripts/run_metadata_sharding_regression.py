"""Fresh sequential whole-gallery acceptance; no competing performance browsers."""
import argparse,json,subprocess,sys,time
from pathlib import Path
S=Path(__file__).resolve().parent;E=S.parent/'美术资产/网页元数据分片_20261120'
def main():
 p=argparse.ArgumentParser();p.add_argument('--online',action='store_true');a=p.parse_args();mode='online' if a.online else 'local'
 jobs=[('native','verify_native_gallery.py',['--no-gui-write','--check-copy']),('abc','verify_abc_appearance_scope.py',['--no-gui-write']),('delta','verify_approved_delta4_gallery.py',[]),('performance','verify_external_gallery.py',[])]
 results=[]
 for name,script,extra in jobs:
  out=E/f'full-{name}-{mode}';out.mkdir(exist_ok=True)
  cmd=[sys.executable,'-X','utf8',str(S/script),'--evidence-dir',str(E),'--output-dir',str(out),*extra,*(['--online'] if a.online else [])]
  start=time.perf_counter();r=subprocess.run(cmd,capture_output=True,encoding='utf-8',errors='replace')
  log=out/'run.log';log.write_text(r.stdout+'\n'+r.stderr,encoding='utf-8')
  row={'check':name,'online':a.online,'exit_code':r.returncode,'seconds':round(time.perf_counter()-start,2),'log':str(log)};results.append(row);print(json.dumps(row),flush=True)
  if r.returncode:break
 result={'result':'PASS' if len(results)==4 and all(r['exit_code']==0 for r in results) else 'FAIL','online':a.online,'checks':results}
 (E/f'sequential-{mode}.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
 return 0 if result['result']=='PASS' else 1
if __name__=='__main__':raise SystemExit(main())
