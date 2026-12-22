"""14:50 user-authorized own render leaves only. Keep media, metadata, source and hosts; no recursive delete."""
import argparse,json,hashlib,importlib.util,os,stat,sys,time,shutil
from pathlib import Path
from datetime import datetime
ap=argparse.ArgumentParser();ap.add_argument('--execute',action='store_true');a=ap.parse_args();TOOLS=Path('C:/ADHD_agent/KB/方法论/tools');sys.path.insert(0,str(TOOLS));spec=importlib.util.spec_from_file_location('_raw_rules',TOOLS/'disk_render_emergency_cleanup.py');rules=importlib.util.module_from_spec(spec);spec.loader.exec_module(rules)
BASES=[Path('E:/CompetitorRender'),Path('D:/CompetitorRender_fromE')];roots=[]
for base in BASES:
 if base.is_dir():roots.extend(p for p in base.iterdir() if p.is_dir() and '01a1f6a7' in p.name)
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120');OUT=D/'渲染目录清理_1450'/datetime.now().strftime('%Y%m%d_%H%M%S_%f');OUT.mkdir(parents=True)
published,bindings,proof=rules.index();known=published['SS']|published['LW'];procs=rules.processes();selected={};retained={};all_links={};root_stats=[];before=rules.free()
# This exact extracted R2 probe is obsolete: its Simple start clock differs from the old source.
# Its R3 replacement is already self-reviewed. Preserve all R2 metadata/build inputs, remove PNG leaves only.
obsolete=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120/原组件探针原帧/20261120-095544-447d8f/out/16024/cycle')
obsolete_names=set();obsolete_proof=None
if obsolete.is_dir():
 current=read(D/'150款报审总索引/manifest.json');latest=next(r for r in current['records'] if r['id']=='16024');replacement=read(Path(latest['manifest']));new=next(r for r in replacement['records'] if r['id']=='16024');assert new['frames']==new['same_frame_timing_pairs']==194 and new['source_apk_sha256']=='371f515e5c34c69786626c7501cd92e9e662584137c9483e16ae1790ffa9df51'
 rows=[json.loads(x) for x in (obsolete/'frames.jsonl').read_text(encoding='utf-8-sig').splitlines() if x.strip()];assert len(rows)==194 and read(obsolete/'done.json')['capture_complete']
 assert abs(rows[0]['simpleStates'][0]['time']-16.166667938232422)<.02
 assert str(new['original_frames']['path'])!=str(obsolete) and new['source_job']!='20261120-095544-447d8f'
 obsolete_names={str(obsolete/'frames'/r['file']) for r in rows};assert all(Path(r['file']).name==r['file'] and rules.FRAME.fullmatch(r['file']) for r in rows)
 obsolete_proof={'technical_job':'20261120-095544-447d8f','replacement_manifest':latest['manifest'],'replacement_manifest_sha256':sha(Path(latest['manifest'])),'replacement_job':new['source_job'],'reason':'R2 technical first Simple time16.1667 mismatches source32.3333; exact194-frame R3 correction now self-reviewed. Metadata, source and host retained.'}
for root in sorted(roots):
 assert root.absolute()==root.resolve() and not root.lstat().st_file_attributes&stat.FILE_ATTRIBUTE_REPARSE_POINT
 for ancestor in root.parents:assert not ancestor.lstat().st_file_attributes&stat.FILE_ATTRIBUTE_REPARSE_POINT
 assert not any(str(root).lower() in cmd.lower() for _,_,cmd in procs),'Own root busy; do not delete running-job leaves'
 files,links=rules.census(root);all_links[str(root)]=links;root_stats.append({'path':str(root),'files':len(files),'logical_bytes':sum(s.st_size for _,s in files)})
 for p,s in files:
  assert p.resolve().is_relative_to(root);kind=rules.classify(p,root,known,bindings,'E');reason=None
  if kind:reason='exact approved+published job/archive binding'
  elif str(p) in obsolete_names:kind={'id':'16024','kind':'obsolete_probe_PNG','binding':obsolete_proof};reason='superseded clock-mismatched R2 technical probe; current R3 media preserved'
  if kind and time.time()-s.st_mtime>=1800:selected[str(p)]={**kind,'reason':reason,'root':str(root),'bytes':s.st_size,'device':s.st_dev,'inode':s.st_ino,'mtime_ns':s.st_mtime_ns,'links':s.st_nlink}
  else:retained[str(p)]=[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns]
plan={'at':datetime.now().astimezone().isoformat(),'authorization':'User-forwarded leader14:50 own rendering cleanup; preserve GIF/MP4/manifests/per-ID JSON/contacts/original bundles+closure/host projects/build scripts; keep in-progress and unapproved new LW media','roots':root_stats,'published_proofs':proof,'obsolete_probe_proof':obsolete_proof,'selected':selected,'retained_files':len(retained),'retained_links':all_links,'before_free_GiB':before,'files_written_to_E':False};(OUT/'执行前清单.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8');(OUT/'保留文件属性.json').write_text(json.dumps(retained,ensure_ascii=False),encoding='utf-8')
deleted=[];errors=[];released=0
if a.execute:
 with (OUT/'已删除逐文件.jsonl').open('w',encoding='utf-8') as journal:
  for name,row in selected.items():
   p=Path(name);root=Path(row['root'])
   try:
    s=p.lstat();assert p.resolve().is_relative_to(root) and not s.st_file_attributes&stat.FILE_ATTRIBUTE_REPARSE_POINT and (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)==(row['device'],row['inode'],row['bytes'],row['mtime_ns'])
    assert p.suffix.lower() in ['.png','.jpg','.jpeg','.zip'] and row['kind'] in ['png_sequence','raw_zip','obsolete_probe_PNG']
    p.unlink();released+=s.st_size if s.st_nlink==1 else 0;deleted.append({'path':name,'id':row['id'],'kind':row['kind'],'bytes':s.st_size});journal.write(json.dumps(deleted[-1],ensure_ascii=False)+'\n');journal.flush()
   except Exception as ex:errors.append({'path':name,'error':str(ex)})
observed={}
for root in roots:
 files,links=rules.census(root);assert links==all_links[str(root)];observed.update({str(p):[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns] for p,s in files})
changed=[p for p,values in retained.items() if observed.get(p)!=values];assert not changed,('Retained files changed',changed[:3])
result={'at':datetime.now().astimezone().isoformat(),'execute':a.execute,'roots':root_stats,'selected_count':len(selected),'deleted_files':len(deleted),'deleted_ids':sorted({r['id'] for r in deleted}),'deleted_logical_GiB':round(sum(r['bytes'] for r in deleted)/2**30,6),'released_content_GiB_estimate':round(released/2**30,6),'retained_files_verified_unchanged':len(retained),'retained_links_verified_unchanged':True,'errors':errors,'before_free_GiB':before,'after_free_GiB':rules.free(),'source_host_final_media_metadata_contact_files_deleted':False,'new_pending_LW_media_deleted':False,'directories_deleted':False,'files_written_to_E':False,'receipt':str(OUT/'执行回执.json')};(OUT/'执行回执.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
