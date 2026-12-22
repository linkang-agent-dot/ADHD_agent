"""Commit the explicitly authorized complete frozen mixed WT, without edits.

No table cherry-pick, no worktree cleanup, no recompilation or deployment.
"""
from pathlib import Path
import json,hashlib,subprocess,collections,re,datetime
R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502';O=R/'完整基座MR_2039更正';O.mkdir(exist_ok=True)
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');BRANCH='feature/bf-slot-v1-df-20261105';PARENT='b776a1d4c8492dfc9d1315beaa7ed32cfc23c87e'
def git(*args):return subprocess.check_output(['git','-C',str(W),*args])
snap=json.loads((E/'review_snapshot_box_v1.json').read_text(encoding='utf-8'));v=json.loads((E/'verification_numeric_v1.json').read_text(encoding='utf-8'));expected=snap['paths'];assert len(expected)==179
start_branch=git('branch','--show-current').decode().strip();assert start_branch in ['work/bf-slot-df-b776-20261105',BRANCH]
assert git('rev-parse','HEAD').decode().strip()==PARENT
already_staged=set(git('diff','--cached','--name-only','-z').decode().strip('\0').split('\0'))-{''};assert already_staged<=set(expected)
def current():
 rows=[(r[:2].decode(),r[3:].decode()) for r in git('status','--porcelain=v1','-z','--untracked-files=all').split(b'\0') if r]
 assert set(p for s,p in rows)==set(expected)
 assert all(hashlib.sha256((W/p).read_bytes()).hexdigest()==h for p,h in expected.items())
 return rows
rows=current();assert v['source_integrity']=={'checked':179,'changed':[]};assert v['export']['exit_code']==0 and v['server_compile']['errors']==0 and v['client_offline_compile']['errors']==0
logs={'export':E/'export_attempt9.log','server':Path(v['server_compile']['log']),'client':Path(v['client_offline_compile']['log']),'tests':E/'slot_tests.log'}
for p in logs.values():assert p.exists(),p
assert hashlib.sha256(logs['server'].read_bytes()).hexdigest()==v['server_compile']['sha256']
assert hashlib.sha256(logs['client'].read_bytes()).hexdigest()==v['client_offline_compile']['log_sha256']
test_text=logs['tests'].read_text(encoding='utf-8');assert re.search(r'通过:\s+44',test_text) and re.search(r'失败:\s+0',test_text)
export_text=logs['export'].read_text(encoding='utf-8');assert all(s in export_text for s in ['protoc 编译成功','generate localization bytes success.','MD5 values generated'])
receipt={'created_at':datetime.datetime.now().astimezone().isoformat(),'requested_action':'Commit all existing mixed base content per latest leader/user correction; code/config/protocol/DK included','wt':str(W),'old_branch':'work/bf-slot-df-b776-20261105','branch':BRANCH,'parent':PARENT,'frozen_review_ref':snap['review_commit'],'actual_expanded_files':len(expected),'current_collapsed_status_rows':len(git('status','--porcelain').decode().splitlines()),'by_root':dict(collections.Counter(p.split('/')[0] for p in expected)),'source_hashes':expected,'prior_validation_reused_with_source_hash_equivalence':{'record':str(E/'verification_numeric_v1.json'),'export_exit':0,'server_errors':0,'client_offline_errors':0,'tests_passed':44,'tests_failed':0,'logs':{k:{'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for k,p in logs.items()}},'source_edits_this_turn':0,'compile_test_export_rerun':False,'not_deployed':True,'known_integration':'Frozen legacy 504/505 and protocol activity tag81 conflict with later target allocations; latest target/code integration not verified; WIP base only.'}
(O/'提交前源文件与验证回执.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
if start_branch!=BRANCH:git('switch','-c',BRANCH)
assert git('branch','--show-current').decode().strip()==BRANCH;current()
spec=O/'owned_paths.nul';spec.write_bytes(('\0'.join(expected)+'\0').encode('utf-8'));git('add','--sparse','--pathspec-from-file='+str(spec),'--pathspec-file-nul')
staged=set(git('diff','--cached','--name-only','-z').decode().strip('\0').split('\0'));assert staged==set(expected)
assert not git('diff','--cached',snap['review_commit'],'--',*expected).strip(),'Staged owned blobs differ from frozen review'
with (O/'commit.log').open('wb') as f:p=subprocess.run(['git','-C',str(W),'commit','-m','X3NEW-3791 提交老虎机完整R6基座供界面分支接续'],stdout=f,stderr=subprocess.STDOUT)
assert p.returncode==0,('commit failed; see',str(O/'commit.log'))
sha=git('log','-1','--format=%H').decode().strip();assert not git('status','--porcelain').strip()
assert set(git('diff','--name-only','HEAD^','HEAD').decode().splitlines())==set(expected)
receipt.update({'commit':sha,'tree':git('rev-parse','HEAD^{tree}').decode().strip(),'clean_after_commit':True,'pushed':False,'MR_created':False})
(O/'本地完整基座提交.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print('FULL_BASE_LOCAL_COMMIT',sha,BRANCH,'179 frozen paths; clean')
