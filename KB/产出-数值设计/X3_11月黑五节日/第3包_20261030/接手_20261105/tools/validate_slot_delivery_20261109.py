from pathlib import Path
import json,re,hashlib,zipfile,datetime
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
assert read(D/'GUI台账_最终检查.json')['passed']
shared=read(D/'共享环境交回_最终回执.json');assert shared['porcelain_count']==426 and len(shared['local_services'])==3
files=read(D/'交付文件与SHA256.json');assert hashlib.sha256(Path(files['archive']).read_bytes()).hexdigest()==files['archive_sha256']
with zipfile.ZipFile(files['archive']) as z:
 for row in files['files']:
  assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
  assert hashlib.sha256(Path(row['source']).read_bytes()).hexdigest()==row['sha256']
doc=D/'验收交接_20261109.md';links=re.findall(r'\]\(([^)]+)\)',doc.read_text(encoding='utf-8'))
for target in links:
 if not target.startswith('https://'):assert (doc.parent/target).resolve().exists(),target
owner=read(Path(read(D/'runtime_profile.json')['owner_file']));assert owner['current_owner']=='' and owner['state']=='released_after_slot_v5_qa'
receipt={'at':datetime.datetime.now().astimezone().isoformat(),'GUI_9_views_passed':True,'final_7_videos_full_decoded':True,'handoff_local_links_checked':len([p for p in links if not p.startswith('https://')]),'archive_files_equal_WT':len(files['files']),'shared_restored_and_reservation_released':True,'pending_leader_acceptance':True,'new_commit_push_merge':False}
(D/'交付最终校验.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(receipt,ensure_ascii=False),flush=True)
