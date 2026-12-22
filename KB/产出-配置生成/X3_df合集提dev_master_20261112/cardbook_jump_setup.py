import json,os,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent/'CardBookJump_CertPreview_重做5416';inv=json.loads((HERE/'inventory.json').read_text(encoding='utf-8'));wt=Path(r'D:\x3p-wt-cardbook-jump-certpreview-df-20261112');branch='fix/cardbook-jump-certpreview-df-20261112'
env={**os.environ,'GIT_LFS_SKIP_SMUDGE':'1','PYTHONUTF8':'1','TMP':r'D:\X3Export\bf-bundle-hook-temp','TEMP':r'D:\X3Export\bf-bundle-hook-temp'}
assert not wt.exists()
subprocess.run(['git','-C',r'C:\x3-project','worktree','add','--no-checkout','-b',branch,str(wt),inv['base']],check=True,env=env)
subprocess.run(['git','-C',str(wt),'config','--worktree','core.sparseCheckout','true'],check=True)
patterns=['/.gitattributes','/.gitmodules','/AGENTS.md','/.githooks/','/.agents/skills/displaykey/','/scripts/','/gdconfig/scripts/','/gdconfig/.gitattributes','/gdconfig/tsv/i18n/Text__Text.tsv','/client/Assets/Scripts/','/client/Assets/csc.rsp']
subprocess.run(['git','-C',str(wt),'sparse-checkout','set','--no-cone','--stdin'],input=('\n'.join(patterns)+'\n').encode(),check=True,env=env)
subprocess.run(['git','-C',str(wt),'checkout',branch],check=True,env=env)
assert subprocess.check_output(['git','-C',str(wt),'branch','--show-current']).decode().strip()==branch
assert not subprocess.check_output(['git','-C',str(wt),'status','--porcelain']).strip()
for f in inv['files']:assert (wt/f).read_bytes()==(HERE/('df_'+Path(f).name)).read_bytes()
(HERE/'worktree.json').write_text(json.dumps({'wt':str(wt),'branch':branch,'base':inv['base']},indent=2),encoding='utf-8');print('isolated df branch ready',branch,flush=True)
