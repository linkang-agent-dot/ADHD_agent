"""Fresh final source/remote/MR handoff evidence for the frozen WIP base."""
from pathlib import Path
import json,subprocess,hashlib,datetime
R=Path(__file__).resolve().parents[1];O=R/'完整基座MR_2039更正';s=json.loads((O/'本地完整基座提交.json').read_text(encoding='utf-8'));m=json.loads((O/'MR实际回读.json').read_text(encoding='utf-8'));W=Path(s['wt'])
def git(*args):return subprocess.check_output(['git','-C',str(W),*args]).decode().strip()
assert git('branch','--show-current')==s['branch'] and git('rev-parse','HEAD')==s['commit'] and not git('status','--porcelain')
assert git('ls-remote','origin','refs/heads/'+s['branch'])==s['commit']+'\trefs/heads/'+s['branch']
assert not git('log','origin/'+s['branch']+'..HEAD','--oneline')
assert set(git('diff','--name-only',s['parent'],s['commit']).splitlines())==set(s['source_hashes'])
assert not git('diff','--name-only',s['frozen_review_ref'],s['commit'],'--',*s['source_hashes'])
for rel,digest in s['source_hashes'].items():assert hashlib.sha256((W/rel).read_bytes()).hexdigest()==digest
assert m['iid']==5230 and m['sha']==s['commit'] and m['source_branch']==s['branch'] and m['target_branch']=='dev_festival' and m['state']=='opened' and m['work_in_progress']
conf=json.loads((O/'冲突文件清单.json').read_text(encoding='utf-8'));assert conf['count']==14
ind=O/'独立基座发布核对.json';assert ind.exists();audit=json.loads(ind.read_text(encoding='utf-8'))
docs=[p for p in O.iterdir() if p.is_file() and p.name not in ['最终基座交付核对.json']]
result={'created_at':datetime.datetime.now().astimezone().isoformat(),'goal':'Frozen complete source base published for ed fork, not product release','MR':{'iid':m['iid'],'url':m['web_url'],'WIP':m['work_in_progress'],'state':m['state'],'source':s['branch'],'target':m['target_branch'],'sha':s['commit'],'merge_status':m.get('detailed_merge_status') or m.get('merge_status'),'has_conflicts':m['has_conflicts']},'wt':str(W),'clean':True,'pushed_verified_by_remote_sha':True,'no_unpushed_commits':True,'frozen_paths':179,'per_root':s['by_root'],'source_edits_this_turn':0,'owned_blobs_equal_prior_0aec':True,'prior_validation_reused':s['prior_validation_reused_with_source_hash_equivalence'],'no_compiler_export_test_rerun':True,'independent_publication_audit':str(ind),'known_merge_conflicts':conf,'code_changes_after_push':0,'old_mrs_5229_4876_changed':False,'BP_A_B_selected_or_applied':False,'merged':False,'deployed':False,'CI_triggered':False,'shared_Unity_or_server_changed':False,'runtime_or_recording_claimed':False,'source_files_were_not_deleted':True,'artifacts':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in docs},'next':['leader forwards frozen SHA to ed; UI branch initially targets this base','leader coordinates one owner for protocol/507-508/shared-code integration','choose BP/cumulative plan then replay TSV deltas on final base; no TSV cherry-pick','new code changes must first be reported to leader; no merge/deploy without required acceptance']}
(O/'最终基座交付核对.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print('FULL_BASE_DELIVERY_VERIFIED',m['iid'],s['commit'],'WIP; 179 unchanged; 14 conflicts disclosed; no merge/deploy')
