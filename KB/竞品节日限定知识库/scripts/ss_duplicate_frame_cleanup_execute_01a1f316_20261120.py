"""Execute only the exact duplicate-PNG list explicitly approved by the user on2026-11-20."""
import hashlib,json,re,shutil,zipfile,zlib
from datetime import datetime
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');D=A/'清理申请_已归档重复原PNG_1532';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));proposal=D/'保留与删除清单.json';m=read(proposal);receipt_path=D/'执行回执_用户已确认.json';assert not receipt_path.exists() and m['read_only_proposal'] and not m['deletion_executed'] and m['total_files']==7931
assert hashlib.sha256(Path(m['source_manifest_snapshot']).read_bytes()).hexdigest()==m['source_manifest_SHA256'];base=(E/'原生作业').resolve();targets=[];keep=[];seen=set();free_before=shutil.disk_usage(E).free
for r in m['rows']:
 root=Path(r['delete_only_after_user_approval']).resolve();assert root.is_relative_to(base) and root.name=='frames' and root.parent.name=='cycle' and root.parent.parent.name==r['id'] and root.parent.parent.parent.name=='out';job=root.parent.parent.parent.parent.name;assert re.fullmatch(r'\d{8}-\d{6}-[0-9a-f]{6}',job) and root==base/job/'out'/r['id']/'cycle/frames';assert str(root) not in seen;seen.add(str(root))
 files=sorted(root.glob('frame_*.png'));assert len(files)==r['files'] and set(files)==set(root.iterdir()) and all(p.is_file() and not p.is_symlink() for p in files);assert sum(p.stat().st_size for p in files)==r['bytes']
 archive=Path(r['retained_original_PNG_ZIP']);assert hashlib.sha256(archive.read_bytes()).hexdigest()==r['ZIP_SHA256']
 with zipfile.ZipFile(archive) as z:
  entries={i.filename:i for i in z.infolist() if i.filename.startswith('frames/frame_') and i.filename.endswith('.png')};assert len(entries)==len(files)
  for p in files:
   b=p.read_bytes();i=entries['frames/'+p.name];assert i.file_size==len(b) and i.CRC==zlib.crc32(b);targets.append((p,len(b)))
 preserved=[archive,*[Path(v) for v in r['keep_cover_detail_mp4'].values()],*[root.parent/n for n in ['probe.json','done.json','frames.jsonl']]];assert all(p.is_file() for p in preserved);keep.extend(preserved)
assert len(targets)==m['total_files'] and sum(n for _,n in targets)==m['total_bytes'];assert not set(p for p,_ in targets)&set(keep)
approval={'at':datetime.now().astimezone().isoformat(),'user_explicit_answer':'允许，仅删除清单内重复 PNG','approval_scope':'Only this proposal7931 duplicate PNG files; no directories, ZIPs, source assets, media or receipts','proposal':str(proposal),'proposal_sha256':hashlib.sha256(proposal.read_bytes()).hexdigest(),'validated_files':len(targets),'validated_bytes':sum(n for _,n in targets)};(D/'用户确认与执行前校验.json').write_text(json.dumps(approval,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'all_preflight_checks_passed':True,'deleting_only_PNG_files':len(targets),'GiB':round(m['total_bytes']/2**30,3)}),flush=True)
with (D/'已删PNG逐项.jsonl').open('w',encoding='utf-8') as log:
 for p,n in targets:p.unlink();log.write(json.dumps({'path':str(p),'bytes':n},ensure_ascii=False)+'\n')
assert all(not p.exists() for p,_ in targets) and all(p.is_file() for p in keep);result={**approval,'deletion_executed':True,'deleted_files':len(targets),'deleted_logical_bytes':sum(n for _,n in targets),'all_listed_PNG_absent':True,'all_required_ZIP_media_and_metadata_present':True,'directories_deleted':False,'other_files_deleted':False,'free_before_GiB':round(free_before/2**30,3),'free_after_GiB':round(shutil.disk_usage(E).free/2**30,3),'at_completed':datetime.now().astimezone().isoformat()};receipt_path.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'receipt':str(receipt_path),'deleted_files':len(targets),'deleted_GiB':round(m['total_bytes']/2**30,3),'free_after_GiB':result['free_after_GiB'],'required_outputs_preserved':True},ensure_ascii=False))
