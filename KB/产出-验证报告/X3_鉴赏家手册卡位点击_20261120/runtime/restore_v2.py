import hashlib,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).parent
repo=Path('C:/x3-project')
prefab=repo/'client/Assets/Res/UI/Prefab/CardBook/UICardBookHandbook.prefab'
source=repo/'client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs'
assert source.read_bytes()==(ROOT/'original.cs').read_bytes(),'Original C# changed after restoration'
assert prefab.read_bytes()==(ROOT/'handbook-patched.prefab').read_bytes(),'Later prefab edit; refusing overwrite'
env=dict(os.environ,GIT_OPTIONAL_LOCKS='0')
def git(*a):return subprocess.check_output(['git','-C',str(repo),*a],env=env)
assert git('rev-parse','HEAD')==(ROOT/'head-original.txt').read_bytes()
assert git('ls-files','-s','-z')==(ROOT/'index-original.bin').read_bytes()
prefab.write_bytes((ROOT/'handbook-original.prefab').read_bytes())
status=git('status','--porcelain=v1','-z','--untracked-files=all')
(ROOT/'status-restored.bin').write_bytes(status)
r={'source_exact':True,'prefab_exact':True,'head_exact':True,'index_entries_exact':True,
   'status_exact':status==(ROOT/'status-original.bin').read_bytes(),
   'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
   'prefab_sha256':hashlib.sha256(prefab.read_bytes()).hexdigest()}
(ROOT/'restore-receipt.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
print(json.dumps(r))
