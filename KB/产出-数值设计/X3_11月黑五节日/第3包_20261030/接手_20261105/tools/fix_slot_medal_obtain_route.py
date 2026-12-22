"""Make a replacement branch for the independently found circular obtain link.

The previously reviewed 30 config blobs are copied only after proving the target
has not changed. No cherry-pick, no existing MR branch mutation, no code edits.
"""
from pathlib import Path
import subprocess,json,hashlib,shutil
from replay_slot_config_mr import Records
W=Path('D:/X3Worktrees/bf-slot-config-df-20261106')
O=Path(__file__).resolve().parents[1]/'数值配置_v1_1502/配置MR拆分'
SOURCE='c32c4e508180d6487db7c3a0bdb88faaa8b9340c'
BRANCH='feature/bf-slot-config-v2-dev_festival-20261106'
def git(*a):return subprocess.check_output(['git','-C',str(W),*a])
assert git('branch','--show-current').decode().strip()=='feature/bf-slot-config-dev_festival-20261106'
assert not git('status','--porcelain').strip()
plan=json.loads((O/'replay_plan.json').read_text(encoding='utf-8'))
target=git('rev-parse','origin/dev_festival').decode().strip()
paths=list(plan['outputs'])
assert not git('diff','--name-only',plan['target'],target,'--',*paths).strip(),'Target advanced on owned paths: must replay conflicts first'
blobs={p:git('show',SOURCE+':'+p) for p in paths}
archive=O/'v1_MR5228_历史';archive.mkdir(exist_ok=True)
for name in ['replay_plan.json','commit_receipt.json','push_verify.json','mr_readback.json','export_receipt.json','review_snapshot.json','配置拆分数值同一性.json','主会话复核关键证据.json','说明页当前哈希.json','MR说明.md']:
    p=O/name
    if p.exists():assert not (archive/name).exists();shutil.copyfile(p,archive/name)
git('switch','--no-track','-c',BRANCH,target)
p='gdconfig/tsv/Item__Item.tsv';t=Records(blobs[p]);ix=t.ids()['3791002'];col=t.rows[5].index('ObtainID');r=t.rows[ix].copy();assert r[col]=='965208';r[col]='965207';t.change(ix,r);blobs[p]=t.bytes()
for p,raw in blobs.items():(W/p).parent.mkdir(parents=True,exist_ok=True);(W/p).write_bytes(raw)
plan.update({'branch':BRANCH,'target':target,'previous_config_commit':SOURCE,'outputs':{p:hashlib.sha256(v).hexdigest() for p,v in blobs.items()},'cell_overrides':[{'path':'gdconfig/tsv/Item__Item.tsv','id':'3791002','field':'ObtainID','before':'965208','after':'965207','reason':'Get-more route must lead to main activity103791 which produces medals, not exchange103793 which only consumes medals'}]})
(O/'replay_plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8')
changed=[p for p in paths if (W/p).read_bytes()!=git('show',SOURCE+':'+p)]
assert changed==['gdconfig/tsv/Item__Item.tsv'],changed
diff='1\t1\tgdconfig/tsv/Item__Item.tsv (physical source comparison; new files not staged yet)'
(O/'获取途径修复计划.json').write_text(json.dumps({'source':SOURCE,'target':target,'branch':BRANCH,'business_cell_changes':plan['cell_overrides'],'source_diff_numstat':diff,'other_29_config_files_equal':True,'non_config_paths_equal':True},ensure_ascii=False,indent=2),encoding='utf-8')
print('REPLACEMENT_BRANCH_READY',BRANCH)
