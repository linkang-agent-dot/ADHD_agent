"""Authorized !5479 increment after !5478. Preserve all other files and old evidence."""
import hashlib,json,subprocess,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent
WT=Path(r'D:\x3p-wt-bf-df-sync-master-20261112')
BASE='0ec9b18a501fba45e87899f78e3f9a5360f2950b'
HEAD='f5fbe3c97a9d87e01510cbd493a0e4e86bb5dec7'
FILES=['client/Assets/Scripts/UI/Club/HeroClubQteAudio.cs','client/Assets/Scripts/UI/Club/UIHeroClub.Qte.cs']
def git(*args):return subprocess.check_output(['git','-C',str(WT),*args])
assert git('branch','--show-current').decode().strip()=='feature/bf-df-sync-master-20261112'
assert not git('status','--porcelain').strip(),'do not overwrite in-flight edits'
assert git('diff','--name-only',BASE,HEAD).decode().splitlines()==FILES
changes=[]
for f in FILES:
    b,h=git('show',BASE+':'+f),git('show',HEAD+':'+f)
    current=(WT/f).read_bytes()
    assert current in (b,h),'target file diverged, require three-way review:'+f
    changes.append({'file':f,'before_sha256':hashlib.sha256(current).hexdigest(),'source_base_sha256':hashlib.sha256(b).hexdigest(),'source_head_sha256':hashlib.sha256(h).hexdigest(),'already':current==h})
for name in ['source_mrs.json','master_final_verification.json']:
    backup=HERE/(Path(name).stem+'_before_5479.json')
    if not backup.exists():shutil.copyfile(HERE/name,backup)
inv=json.loads((HERE/'source_mrs.json').read_text(encoding='utf-8'))
m=json.loads((HERE/'MR5479_source.json').read_text(encoding='utf-8-sig'))
entry={k:m.get(k) for k in ['iid','title','state','sha','merge_commit_sha','target_branch','merged_at','diff_refs','web_url']}
entry.update(base=BASE,files=FILES)
if not any(x['iid']==5479 for x in inv['mrs']):inv['mrs'].append(entry)
inv['authorized_source_cutoff']=HEAD
(HERE/'source_mrs.json').write_text(json.dumps(inv,ensure_ascii=False,indent=2),encoding='utf-8')
inspection=json.loads((HERE/'inspection.json').read_text(encoding='utf-8'))
inspection['references'].append(str(HERE/'MR5479_source.json'))
inspection['nodes'].append({'path':'UIHeroClub/QTE/TickLayerQte (lifecycle source binding)','parent_chain':['UIHeroClub','QTE video completion'], 'layout_owner':'No layout changes; UIHeroClub.Qte owns frame callback lifecycle', 'layout':{'layout_changes':False,'source_diff':'+24/-1 lines in two C# files'}, 'binding_review':'After mQtePlayer becomes null, keep audio Tick only until IsFadingOut is false, then Dispose audio and unregister this listener. Source !5479, dependent !5478, exact prior source baseline verified.'})
(HERE/'inspection.json').write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8')
manifest=json.loads((HERE/'gui-evidence.json').read_text(encoding='utf-8'))
manifest['build']={'status':'pending','reason':'!5479 authorized two-file increment requires a new offline compile'}
(HERE/'gui-evidence.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
for f in FILES:(WT/f).write_bytes(git('show',HEAD+':'+f))
report={'source_mr':5479,'base':BASE,'head':HEAD,'changes':changes,'applied_to_master':True,'dev_pending_dependency':5443,'no_tsv_changes':True}
(HERE/'5479_apply.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('applied !5479 exact source content to two master files; dev planned after !5478')
