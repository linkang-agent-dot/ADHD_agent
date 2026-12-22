"""Write reviewable keep/delete manifest for byte-identical old-job copies; never delete."""
import hashlib,json
from pathlib import Path
root=Path(r'D:\gamelab_cache\la_device_presentation_20261117\original_continue\results')
kb=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\LA_真机展示\原客户端续取证')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
delete=[];keep=[];skipped=[]
for job in root.iterdir():
    if not job.is_dir() or not (job/'out').is_dir():continue
    canonical=job/'out'/job.name
    if canonical.is_dir():keep.append(str(canonical))
    for candidate in (job/'out').iterdir():
        if not candidate.is_dir() or candidate.name==job.name:continue
        canonical_old=root/candidate.name/'out'/candidate.name
        files=list(candidate.rglob('*'));regular=[p for p in files if p.is_file()]
        proof=[];same=bool(regular)
        for p in regular:
            original=canonical_old/p.relative_to(candidate)
            if p.is_symlink() or not original.is_file() or p.stat().st_size!=original.stat().st_size:same=False;break
            copied_sha=sha(p);original_sha=sha(original)
            if copied_sha!=original_sha:same=False;break
            proof.append({'relative_path':str(p.relative_to(candidate)),'sha256':copied_sha,'kept_original_sha256':original_sha})
        if same:delete.append({'path':str(candidate),'verified_identical_to_kept':str(canonical_old),'file_count':len(regular),'bytes':sum(p.stat().st_size for p in regular),'file_sha_proof':proof})
        else:skipped.append(str(candidate))
report={'action':'review_only_no_deletion_performed','scope':str(root),'keep_dirs':keep,'delete_dirs':delete,'skipped_unverified':skipped,'reclaimable_bytes':sum(x['bytes'] for x in delete),'deletion_requires_explicit_confirmation':True}
(kb/'重复回收缓存_保留删除清单.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'plan':str(kb/'重复回收缓存_保留删除清单.json'),'verified_duplicate_folders':len(delete),'keep_unique_dirs':len(keep),'reclaimable_bytes':report['reclaimable_bytes'],'skipped':len(skipped)},ensure_ascii=False))
