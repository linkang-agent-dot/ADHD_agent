"""Read-only cleanup proposal: prove loose native PNG duplicates against retained original ZIPs."""
import argparse,hashlib,json,zipfile,zlib
from datetime import datetime
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));ap=argparse.ArgumentParser();ap.add_argument('--manifest',type=Path,required=True);ap.add_argument('--name',required=True);ap.add_argument('--qualified-only',action='store_true');ap.add_argument('--skip-missing-loose',action='store_true');args=ap.parse_args();source_bytes=args.manifest.read_bytes();m=json.loads(source_bytes.decode('utf-8-sig'));rows=[];skipped=[];seen=set()
for r in m['records']:
 if args.qualified_only and not r.get('qualified'):continue
 if not r.get('source_native_job'):
  assert args.skip_missing_loose;skipped.append({'id':r['id'],'reason':'no own native-job binding'});continue
 sid=r['id'];root=(E/'原生作业'/r['source_native_job']/'out'/sid/'cycle/frames').resolve();assert root.is_relative_to((E/'原生作业').resolve())
 if args.skip_missing_loose and not root.is_dir():skipped.append({'id':sid,'reason':'no duplicate local loose PNG directory; nothing proposed for deletion'});continue
 assert str(root) not in seen;seen.add(str(root))
 archive=Path(r['original_frames']['path']);assert hashlib.sha256(archive.read_bytes()).hexdigest()==r['original_frames']['sha256'];files=sorted(root.glob('frame_*.png'));assert len(files)==r['frames'] and all(p.is_file() for p in root.iterdir()) and set(files)==set(root.iterdir())
 with zipfile.ZipFile(archive) as z:
  entries={i.filename:i for i in z.infolist() if i.filename.startswith('frames/frame_') and i.filename.endswith('.png')};assert len(entries)==len(files)
  for p in files:
   i=entries['frames/'+p.name];b=p.read_bytes();assert i.file_size==len(b) and i.CRC==zlib.crc32(b)
 rows.append({'id':sid,'delete_only_after_user_approval':str(root),'files':len(files),'bytes':sum(p.stat().st_size for p in files),'retained_original_PNG_ZIP':str(archive),'ZIP_SHA256':r['original_frames']['sha256'],'all_loose_PNG_sizes_and_CRC_match_original_ZIP':True,'keep_cover_detail_mp4':{k:r[k]['path'] for k in ['cover','detail','mp4']},'keep_cycle_probe_done_frames_jsonl':str(root.parent)})
out=A/args.name;assert not out.exists();out.mkdir();(out/'source_manifest_snapshot.json').write_bytes(source_bytes);report={'at':datetime.now().astimezone().isoformat(),'source_manifest':str(args.manifest),'source_manifest_snapshot':str(out/'source_manifest_snapshot.json'),'source_manifest_SHA256':hashlib.sha256(source_bytes).hexdigest(),'read_only_proposal':True,'deletion_executed':False,'rows':rows,'skipped':skipped,'total_bytes':sum(r['bytes'] for r in rows),'total_files':sum(r['files'] for r in rows)};(out/'保留与删除清单.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
lines=['# 待用户确认：仅本窗重复松散PNG','',f'可释放 {report["total_bytes"]/2**30:.3f} GiB，共 {report["total_files"]} 个PNG。尚未删除任何文件。','', '保留：全部原帧ZIP、封面GIF、全区间GIF/MP4、原源bundle、宿主、接触表、manifest、probe/done/frames.jsonl及卸载归还回执。仅以下frames目录待确认删除；目录内逐张大小/CRC与保留ZIP一致，ZIP SHA与冻结报审一致。','']
for row in rows:lines.append(f'- {row["id"]}：`{row["delete_only_after_user_approval"]}`（{row["files"]}张，{row["bytes"]/2**20:.1f} MiB）；保留 `{row["retained_original_PNG_ZIP"]}`。')
(out/'README.md').write_text('\n'.join(lines)+'\n',encoding='utf-8');print(json.dumps({'proposal':str(out/'README.md'),'total_GiB':round(report['total_bytes']/2**30,3),'files':report['total_files'],'executed':False},ensure_ascii=False))
