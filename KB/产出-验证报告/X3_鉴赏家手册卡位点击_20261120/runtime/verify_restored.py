import json,os,subprocess,hashlib
from pathlib import Path
root=Path(__file__).parent
env=dict(os.environ,GIT_OPTIONAL_LOCKS='0')
def git(*args):return subprocess.check_output(['git','-C','C:/x3-project',*args],env=env)
assert git('rev-parse','HEAD')==(root/'head-original.txt').read_bytes()
assert git('ls-files','-s','-z')==(root/'index-original.bin').read_bytes()
assert git('status','--porcelain=v1','-z','--untracked-files=all')==(root/'status-original.bin').read_bytes()
assert Path('C:/x3-project/client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs').read_bytes()==(root/'original.cs').read_bytes()
assert Path('C:/x3-project/client/Assets/Res/UI/Prefab/CardBook/UICardBookHandbook.prefab').read_bytes()==(root/'handbook-original.prefab').read_bytes()
owner=json.loads(Path('C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/海妖拼图_20261030/共享Unity_20261102.json').read_text(encoding='utf-8'))
assert owner['current_owner']=='user(linkang)'
print(json.dumps({'fresh_post_handoff_restore_check':'PASS','current_owner':owner['current_owner']},ensure_ascii=False))
