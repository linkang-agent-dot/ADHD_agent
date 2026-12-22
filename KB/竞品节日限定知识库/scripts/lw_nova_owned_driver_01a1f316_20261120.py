"""Owned retry21 view and adapters; never edit the main window's stager/project/cache."""
import argparse, hashlib, json, os, shutil, sys, zlib
from pathlib import Path
R=Path(__file__).resolve().parent.parent
E=Path('E:/CompetitorRender/LWNova_01a1f316_20261120')
P=R/'美术资产/交付暂存/A主城_20261119'
B=Path('D:/gamelab_cache/last_war/city_dlc_20261119')
V=E/'source_view'; N=V/'night'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['import','audit-nova','audit-topology','stage','attach']);ap.add_argument('--ids',nargs='+');ap.add_argument('--revision');ap.add_argument('--fetched',type=Path);ap.add_argument('--simple',action='store_true');a=ap.parse_args()
q=read(P/'LW_Nova重试_01a1f316/重试队列.json');allowed=set(q['Nova_ids']+q['dual_Director_ids'])
assert not a.ids or set(a.ids)<=allowed
if a.mode=='import':
 assert a.fetched and a.fetched.is_dir()
 plan=read(E/'必要原源计划.json');(V/'original_cdn').mkdir(parents=True,exist_ok=True);N.mkdir(exist_ok=True)
 rows=plan['existing']+[{'source':b,'path':str(a.fetched/b['name']),'receipt':str(a.fetched/(b['name']+'.receipt.json'))} for b in plan['pending']]
 for item in rows:
  b=item['source'];src=Path(item['path']);receipt=read(Path(item['receipt']));raw=src.read_bytes()
  assert receipt['accepted'] and len(raw)==b['size'] and zlib.crc32(raw)==b['crc'] and sha(src)==receipt['sha256']
  dst=V/'original_cdn'/b['name']
  if not dst.exists():shutil.copyfile(src,dst)
  assert sha(dst)==receipt['sha256'];dst.with_suffix('.bundle.receipt.json').write_text(json.dumps(receipt),encoding='utf-8')
 shutil.copyfile(B/'city_root_dlc_map.json',V/'city_root_dlc_map.json')
 for name in ['particle_only_candidates.json','WorldCamera_original_il.json','MobileTouchCamera_rotation_il.json']+[sid+'_runtime_support.json' for sid in q['Nova_ids']]:shutil.copyfile(B/'night'/name,N/name)
 print(json.dumps({'imported':len(rows),'view':str(V)}));sys.exit()
if a.mode in ['audit-nova','audit-topology','stage']:
 N.mkdir(parents=True,exist_ok=True)
 filename={'audit-nova':'audit_lw_nova_counter_materials.py','audit-topology':'audit_lw_source_playback_topology.py','stage':'stage_lw_particle_batch.py'}[a.mode]
 src=R/'scripts'/filename;code=src.read_text(encoding='utf-8-sig')
 old="Path(r'D:\\gamelab_cache\\last_war\\city_dlc_20261119"+('\\night' if a.mode=='audit-topology' else '')+"')"
 assert code.count(old)==1;code=code.replace(old,repr(N if a.mode=='audit-topology' else V).replace('WindowsPath','Path'))
 if a.mode=='audit-topology':
  old="scope=read(stage/'LW_前半_范围与进度.json');assert set(args.ids)<={r['id'] for r in scope['records']}-set(scope.get('delegation',{}).get('ids',[]))"
  assert old in code;code=code.replace(old,"assert set(args.ids)<=set("+repr(sorted(allowed))+")")
 if a.mode=='stage':
  assert a.ids and a.revision and set(a.ids)<=set(q['Nova_ids'])
  old="assert output_root.resolve().is_relative_to((ROOT/'美术资产/交付暂存/A主城_20261119/原AWM输入').resolve()) or output_root.resolve().is_relative_to(Path('E:/CompetitorRender/LWFront_01a1f32a_20261119/原AWM输入').resolve())"
  assert old in code;code=code.replace(old,"assert output_root.resolve()==Path('E:/CompetitorRender/LWNova_01a1f316_20261120/原生输入').resolve()")
  start=code.index('    scope=json.loads(');end=code.index('\ngroups={}',start)
  code=code[:start]+"    assert wanted<=set("+repr(q['Nova_ids'])+")\n"+code[end:]
  sys.argv=[str(src),'--skin-ids',*a.ids,'--revision',a.revision,'--timeline','--restore-nova-distortion','--output-root',str(E/'原生输入'),'--camera-padding','1.25','--width','1024','--height','1024']+(['--restore-simple-animation'] if a.simple else [])
 else:sys.argv=[str(src),'--ids',*a.ids]
 snap=E/'adapter_sources';snap.mkdir(exist_ok=True);(snap/(filename+'.adapted.py')).write_text(code,encoding='utf-8')
 exec(compile(code,str(src),'exec'),{'__file__':str(src),'__name__':'__main__'});sys.exit()
if a.mode=='attach':
 out=E/'原生输入'/('lwcity_'+a.revision);assert out.is_dir() and not (out/'input.json').exists()
 frozen=Path('E:/CompetitorRender/LWFront_01a1f32a_20261119/原AWM输入/lwcity_v23-nova-timeline-LL4-0628')
 archive=P/'原宿主_v23-before-retained-seven-0649';m=read(archive/'manifest.json');ident=read(frozen/'input.json')
 assert sha(frozen/'LwCityOriginal.apk')==m['apk_sha256']==ident['sha256']
 for f in m['files']:assert sha(Path(f['archive']))==f['sha256']
 for name in ['LwCityOriginal.apk','device_batch.py','png_probe.py']:shutil.copyfile(frozen/name,out/name)
 ident.update(revision=a.revision,source_revision='v23-nova-timeline-LL4-0628',source_archive=str(archive),source_archive_manifest_sha256=sha(archive/'manifest.json'))
 (out/'input.json').write_text(json.dumps(ident,indent=2),encoding='utf-8')
 print(json.dumps({'input':str(out),'apk_sha256':ident['sha256'],'source_archive':str(archive)},ensure_ascii=False))
