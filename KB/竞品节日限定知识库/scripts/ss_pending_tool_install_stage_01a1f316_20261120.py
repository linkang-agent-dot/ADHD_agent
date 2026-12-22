"""DEPRECATED: AWM drops prior install sessions at new-job start; never use cross-job install adoption."""
raise SystemExit('Deprecated: start a new own-tool install and confirm within the same own lease; never adopt a prior job session.')
import json,os,shutil
from pathlib import Path
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');src=E/'原生输入/ss_visibility_S401_v13_1530';dest=E/'原生输入/ss_visibility_S401r3_v13_1553';assert src.is_dir() and not dest.exists()
def copy(src,dst):return shutil.copyfile(src,dst) if Path(src).name in ['device_batch.py','input.json'] else os.link(src,dst)
shutil.copytree(src,dest,copy_function=copy);p=dest/'device_batch.py';s=p.read_text(encoding='utf-8-sig');marker='try:\n identity=';assert s.count(marker)==1
helper='''def verify_owned_installed_apk(expected):
 line=text('shell','pm','path',PKG,check=False)
 if not line.startswith('package:'):return False
 path=line.splitlines()[0][len('package:'):];digest=hashlib.sha256(call('exec-out','cat',path).stdout).hexdigest()
 assert digest==expected,'Installed APK does not match this frozen tool; refuse adoption/uninstall'
 receipt['installed_APK_SHA256']=digest;receipt['adopted_only_exact_own_pending_APK']=True
 return True
'''
s=s.replace(marker,helper+'\n'+marker)
old="assert not receipt['preexisting_target'],'Refuse preexisting own tool'";assert s.count(old)==1;s=s.replace(old,"assert not receipt['preexisting_target'] or verify_owned_installed_apk(identity['sha256']),'Foreign preexisting package refused'")
old="receipt['install']=text('install',str(apk));installed=True";assert s.count(old)==1
new="""
 print('AWAIT_AUTHORIZED_PENDING_INSTALL '+PKG,flush=True)
 deadline=time.monotonic()+120
 while not verify_owned_installed_apk(identity['sha256']):
  if time.monotonic()>=deadline:raise RuntimeError('Own pending install not confirmed in120s; no source render attempted')
  time.sleep(1)
 installed=True;receipt['install']='Adopted pending exact own APK after observed system confirmation, SHA verified'
"""
s=s.replace(old,new);p.write_text(s,encoding='utf-8');p=dest/'input.json';m=json.loads(p.read_text(encoding='utf-8-sig'));m.update(revision=dest.name,pending_install_origin_job='20261120-074257-988e4b',pending_install_system_evidence=str(E/'原生作业/20261120-074257-988e4b/awm-device/screen.png'),only_worker_change='Wait at most120s for the observed pending installation of this exact own frozen APK, prove installed APK SHA before use or uninstall; no new install request or source/runtime change');p.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'input':str(dest),'new_APK_requested':False,'exact_installed_APK_SHA_required':True,'uninstall_after_use':True},ensure_ascii=False))
