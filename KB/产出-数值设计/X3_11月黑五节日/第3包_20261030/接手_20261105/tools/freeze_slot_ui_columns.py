"""Freeze exactly four authorized changes in an isolated index for review/compile."""
from pathlib import Path
import subprocess,os,json,hashlib
R=Path(__file__).resolve().parents[1];O=R/'UI配置列_2105';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
def git(*args,env=None):return subprocess.check_output(['git','-C',str(W),*args],env=env).decode().strip()
parent=git('rev-parse','HEAD');assert parent=='f28549cb5ef4aa68e2cd0f3ab4143c8e879c0b87'
expected={'gdconfig/tsv/ActvSlotMachine__ActvSlotMachine.tsv','gdconfig/tsv/ActvSlotMachineReward__ActvSlotMachineReward.tsv','client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/ActvSlotMachine.cs','client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/ActvSlotMachineReward.cs'}
assert set(git('diff','--name-only').splitlines())==expected and not git('diff','--cached','--name-only')
idx=O/'frozen_v2.index';assert not idx.exists();env={**os.environ,'GIT_INDEX_FILE':str(idx)}
git('read-tree',parent,env=env);hashes={}
for rel in sorted(expected):
 blob=git('hash-object','-w',str(W/rel));git('update-index','--add','--cacheinfo','100644,'+blob+','+rel,env=env);hashes[rel]=hashlib.sha256((W/rel).read_bytes()).hexdigest()
tree=git('write-tree',env=env);assert set(git('diff','--name-only',parent,tree).splitlines())==expected
prior=json.loads((R/'数值配置_v1_1502/client_offline/final_3632/input_manifest.json').read_text(encoding='utf-8'));deps=[]
for x in prior['dependency_source_comparison'][1:]:
 actual=git('rev-parse',tree+':'+x['path']);delta=git('diff','--name-only',prior['frozen_tree'],tree,'--',x['path']).splitlines()
 compiled=[p for p in delta if p.endswith(('.cs','.asmdef'))];assert not compiled,'A lower assembly source changed; rebuild it first'
 deps.append({**x,'current_subtree':actual,'whole_subtree_equal':actual==x['input_subtree'],'changed_noncompiled_paths':delta,'compiled_cs_asmdef_source_equal':True})
d={'branch':git('branch','--show-current'),'parent':parent,'tree':tree,'source_sha256':hashes,'dependencies':deps,'actual_index_unchanged':not bool(git('diff','--cached','--name-only')),'files':sorted(expected)}
(O/'冻结输入.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8');print('SLOT_UI_FROZEN',tree,'4 files; dependencies same; index untouched')
