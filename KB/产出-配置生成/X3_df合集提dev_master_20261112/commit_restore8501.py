import argparse,hashlib,json,os,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent/'restore8501'
ap=argparse.ArgumentParser();ap.add_argument('target',choices=['df','dev','master']);t=ap.parse_args().target
audit=json.loads((HERE/f'{t}_table_audit.json').read_text(encoding='utf-8'));exp=json.loads((HERE/f'{t}_export_receipt.json').read_text(encoding='utf-8'));wt=Path(audit['wt']);path='gdconfig/tsv/ActvExchange__ActvExchange.tsv'
def git(*args):return subprocess.check_output(['git','-C',str(wt),*args]).decode().strip()
assert exp['exit']==0 and all(exp['success_signatures'].values())
assert git('branch','--show-current')==audit['branch'] and git('rev-parse','HEAD')==audit['before_tip']
assert hashlib.sha256((wt/path).read_bytes()).hexdigest()==audit['after_table_sha256']
assert git('diff','--name-only').splitlines()==[path] and not git('diff','--cached','--name-only')
version='client/Assets/Scripts/CSShared/Common/Version/VersionControl.cs';before_version=subprocess.check_output(['git','-C',str(wt),'show','HEAD:'+version])
assert b'MESSAGE_VERSION = 2671;' in before_version
subprocess.run(['git','-C',str(wt),'add','--sparse','--',path],check=True)
message=HERE/f'{t}_commit_message.txt';message.write_text('X3NEW-修复挖孔8501补给站货架被钓鱼改版误删\n\n逐字节恢复origin/master的850101-850103，保留原ID与限购。其余兑换行及钓鱼新货架不变。官方row_sync + 单表双向字节审计 + 本人WT完整ExportTable exit0。\n',encoding='utf-8')
env={**os.environ,'PYTHONUTF8':'1','TMP':r'D:\X3Export\bf-bundle-hook-temp','TEMP':r'D:\X3Export\bf-bundle-hook-temp'}
log=HERE/f'{t}_commit.log'
with log.open('wb') as f:p=subprocess.run(['git','-C',str(wt),'commit','-q','-F',str(message)],stdout=f,stderr=subprocess.STDOUT,env=env)
assert p.returncode==0,'normal commit hook failed: '+str(log)
tip=git('rev-parse','HEAD');assert git('diff','--name-only',audit['before_tip'],tip).splitlines()==[path]
assert subprocess.check_output(['git','-C',str(wt),'show','HEAD:'+version])==before_version
assert not git('status','--porcelain')
receipt={'target':t,'tip':tip,'parent':audit['before_tip'],'branch':audit['branch'],'wt':str(wt),'changed_files':[path],'normal_commit_exit':p.returncode,'log':str(log),'protocol_2671_preserved':True,'client_source_and_assets_unchanged_from_previous_compile':True,'new_table_audit':str(HERE/f'{t}_table_audit.json'),'export_receipt':str(HERE/f'{t}_export_receipt.json')}
(HERE/f'{t}_commit_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(receipt,ensure_ascii=False),flush=True)
