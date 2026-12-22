from pathlib import Path
import subprocess,hashlib,json
P=Path(__file__).parent;W=Path(r'D:\X3Worktrees\adina-plate-master-20261119');pre=json.loads((P/'prepare_receipt.json').read_text(encoding='utf-8'));rel=pre['asset']
def git(*a):return subprocess.check_output(['git','-C',str(W),*a]).decode('utf-8-sig').strip()
head=git('rev-parse','HEAD');assert git('rev-parse','HEAD^')==pre['master_base']
assert git('diff','--name-only',pre['master_base'],'HEAD').splitlines()==[rel]
assert pre['approved_sha256'] in git('show','HEAD:'+rel)
assert git('rev-parse','HEAD:'+rel+'.meta')==git('rev-parse',pre['master_base']+':'+rel+'.meta')
assert hashlib.sha256((W/rel).read_bytes()).hexdigest()==pre['approved_sha256']
assert not git('status','--porcelain')
logpath=Path(r'D:\X3Export\adina-plate-master-20261119\export.log');log=logpath.read_text(encoding='utf-8')
signatures=['InputPath: '+str(W/'gdconfig/tsv'),'protoc 编译成功','generate localization bytes success.','MD5 values generated']
assert all(s in log for s in signatures),[(s,s in log) for s in signatures]
errors=[l for l in log.splitlines() if '[Table] ERROR' in l or l.startswith('Traceback (most recent call last):') or l.startswith('Exception:')];assert not errors,errors
warnings=[l for l in log.splitlines() if 'warning:' in l or '[Table] WARN' in l or 'WARNING' in l]
out={**pre,'commit':head,'source_files':[rel],'meta_unchanged':True,'worktree_clean':True,'export_log':str(logpath),'signatures':signatures,'error_count':0,'warning_count':len(warnings),'warning_non_proto':[l for l in warnings if 'Import CustomMessage.proto is unused.' not in l],'runtime':'未碰共享Unity；本次仅搬已验源图并提MR，未做DLC/实机发布验证'}
(P/'verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(out,ensure_ascii=False))
