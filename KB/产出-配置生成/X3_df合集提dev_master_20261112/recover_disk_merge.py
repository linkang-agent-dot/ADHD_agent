import os,subprocess,sys
from pathlib import Path
here=Path(__file__).resolve().parent
t=sys.argv[1];wt=Path(fr'D:\x3p-wt-bf-df-sync-{t}-20261112')
def git(*args):return subprocess.check_output(['git','-C',str(wt),*args])
assert git('diff','--cached','--name-only').strip()==b''
files=git('diff','--name-only').decode().splitlines()
expected=['client/Assets/Scripts/CSShared/Common/Version/VersionControl.cs']
if t=='master':expected+=['client/Assets/Scripts/Entity/Player/HeroChat/HeroChatMeta.cs']
assert sorted(files)==sorted(expected),files
assert subprocess.run(['git','-C',str(wt),'rev-parse','--verify','MERGE_HEAD'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode!=0
(here/f'{t}_disk_failure_partial.patch').write_bytes(git('diff','--binary'))
subprocess.run(['git','-C',str(wt),'restore','--worktree','--',*files],check=True)
tmp=Path(r'D:\X3Export\bf-bundle-hook-temp');tmp.mkdir(exist_ok=True)
env={**os.environ,'TEMP':str(tmp),'TMP':str(tmp),'PYTHONUTF8':'1'}
raise SystemExit(subprocess.run([sys.executable,str(here/'sync_bundle_target.py'),t],env=env).returncode)
