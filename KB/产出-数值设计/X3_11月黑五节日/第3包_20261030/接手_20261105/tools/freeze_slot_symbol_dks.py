"""Freeze just TSV plus its official generated class; prove lower compile inputs."""
from pathlib import Path
import subprocess,json,os,hashlib
R=Path(__file__).resolve().parents[1];O=R/'转轮图案SymbolDKs_2128';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
e=json.loads((O/'导表隔离生成与bytes反查.json').read_text(encoding='utf-8'))
def git(*a,env=None):return subprocess.check_output(['git','-C',str(W),*a],env=env).decode().strip()
assert git('rev-parse','HEAD')==e['parent']=='b774acaed823c813b74f1c8769de4ba2e05b662e'
files=['gdconfig/tsv/ActvSlotMachine__ActvSlotMachine.tsv','client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/ActvSlotMachine.cs']
assert set(git('diff','--name-only').splitlines())==set(files) and not git('diff','--cached','--name-only')
idx=Path('D:/X3Export/slot-symbol-dks-20261106/frozen.index');assert not idx.exists();env={**os.environ,'GIT_INDEX_FILE':str(idx)}
git('read-tree','HEAD',env=env);hashes={}
for rel in files:
 blob=git('hash-object','-w',str(W/rel));git('update-index','--add','--cacheinfo','100644,'+blob+','+rel,env=env);hashes[rel]=hashlib.sha256((W/rel).read_bytes()).hexdigest()
tree=git('write-tree',env=env);assert set(git('diff','--name-only',e['parent'],tree).splitlines())==set(files)
prior=json.loads((R/'数值配置_v1_1502/client_offline/final_3632/input_manifest.json').read_text(encoding='utf-8'));deps=[]
for x in prior['dependency_source_comparison'][1:]:
 actual=git('rev-parse',tree+':'+x['path']);delta=git('diff','--name-only',prior['frozen_tree'],tree,'--',x['path']).splitlines()
 assert not [p for p in delta if p.endswith(('.cs','.asmdef'))],'Lower assembly changed: rebuild it first'
 deps.append({**x,'current_subtree':actual,'whole_subtree_equal':actual==x['input_subtree'],'changed_noncompiled_paths':delta,'compiled_cs_asmdef_source_equal':True})
out={'branch':git('branch','--show-current'),'parent':e['parent'],'tree':tree,'files':files,'source_sha256':hashes,'dependencies':deps,'temporary_index':str(idx),'actual_index_unchanged':not bool(git('diff','--cached','--name-only'))}
(O/'冻结输入.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print('SLOT_SYMBOL_DKS_FROZEN',tree)
