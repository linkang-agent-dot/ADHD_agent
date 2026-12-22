"""Fresh remote, single-file, approved-content and unchanged-GUID receipts."""
from pathlib import Path
from datetime import datetime
import subprocess,json,hashlib
P=Path(__file__).parent
REL='client/Assets/Res/UI/Spirits/Skin/img_heros_card_skin_title_supreme_adina.png'
SHA='da9934577c2bf6ea20cd20c49f22602128002d4532bcf70ab4d4c6e78be30950'
def git(root,*a):
 r=subprocess.run(['git','-C',str(root),*a],capture_output=True,encoding='utf-8',errors='replace',timeout=120)
 if r.returncode:raise RuntimeError(r.stderr)
 return r.stdout.strip()
pre=json.loads((P/'publish_precheck.json').read_text(encoding='utf-8'))
records=[]
for label,head,remote in [('df','e72133eba54ac5abba867689e20a010dd5cc77df','dev_festival'),
 ('dev','929ceb11b840a2d2672c31c81709e956f1a94b83','fix/adina-supreme-plate-v22-dev-20261119')]:
 b=next(r for r in pre if r['label']==label);root=Path(b['root'])
 assert git(root,'rev-parse','HEAD')==head
 assert git(root,'diff','--name-only',b['base'],head)==REL
 assert git(root,'status','--porcelain=v1','--untracked-files=all')==''
 assert git(root,'rev-parse',b['base']+':'+REL+'.meta')==git(root,'rev-parse',head+':'+REL+'.meta')
 assert hashlib.sha256((root/(REL+'.meta')).read_bytes()).hexdigest()==b['meta_sha256']
 assert hashlib.sha256((root/REL).read_bytes()).hexdigest()==SHA
 git(root,'fetch','origin',remote)
 remote_ref='origin/'+remote
 assert git(root,'log',remote_ref+'..HEAD','--oneline')==''
 pointer=git(root,'show',remote_ref+':'+REL)
 assert 'oid sha256:'+SHA in pointer
 remote_head=git(root,'ls-remote','--heads','origin',remote).split()[0]
 if label=='dev':assert remote_head==head
 records.append({'label':label,'commit':head,'remote_branch':remote,'remote_head':remote_head,
   'all_local_commits_on_remote':True,'png_lfs_pointer':pointer,'approved_png_sha256':SHA,
   'changed_files':[REL],'meta_unchanged':True,'guid':b['guid'],'worktree_clean':True})
mr=json.loads((P/'dev_mr_receipt.json').read_text(encoding='utf-8'))
diff=json.loads((P/'dev_mr_diffs.json').read_text(encoding='utf-8'))
assert mr['state']=='opened' and mr['sha']==records[1]['commit'] and mr['target_branch']=='dev'
assert [d['new_path'] for d in diff]==[REL]
result={'checked_at':datetime.now().isoformat(),'records':records,'mr':{k:mr.get(k) for k in ['iid','web_url','state','sha','source_branch','target_branch','has_conflicts','detailed_merge_status']},
 'push_verify_evidence':'df PUSH-VERIFY远端dev_festival=本地e72133eba5；dev只推功能分支929ceb11b8，通过MR!5891待用户合，不声明已合dev。',
 'runtime':'未触碰共享Unity；源图leader已验收，客户端实机/资源包发布未验。'}
(P/'publish_receipt.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'df':records[0]['commit'],'df_remote':records[0]['remote_head'],'dev_feature':records[1]['commit'],'mr':result['mr'],'file_count_each':1,'guid_unchanged':True},ensure_ascii=False,indent=2))
