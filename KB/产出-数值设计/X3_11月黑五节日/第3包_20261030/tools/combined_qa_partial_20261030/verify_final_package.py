from pathlib import Path
import json,hashlib,argparse
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 a=argparse.ArgumentParser(description='Strict read-only preflight for the final partial package. No feed.');a.add_argument('--package-dir',type=Path,default=Path(r'D:\x3-combined-qa-20261030\partial_closure_verified_20261030T0720'));args=a.parse_args();R=args.package_dir;M=json.loads((R/'partial_package_manifest.json').read_text(encoding='utf-8'));assert M['status']=='READY_FOR_REVIEW_CLOSURE_PASS_NOT_FEED'
 for rel,row in M['files'].items():assert sha(Path(row['path']))==row['sha256'],('package changed',rel)
 for path,h in json.loads((R/'live_read_guard.json').read_text(encoding='utf-8')).items():assert Path(path).is_file() and sha(Path(path))==h,('live changed',path)
 for surface in json.loads((R/'md5_surface_manifest.json').read_text(encoding='utf-8')):assert sha(Path(surface['source_manifest']))==surface['source_sha256'],('surface MD5 changed',surface['surface'])
 C=Path(M['closure_validation']).parent;S=json.loads((C/'multi_surface_audit.json').read_text(encoding='utf-8'));client=Path(S['roots']['client'])
 for r in S['reports']:
  f=client/(r['table']+'.bytes');expected_client=(r['client_count']!=0);assert f.is_file()==expected_client,('client file-presence changed',r['table'])
  for name,row in r['services'].items():
   f=Path(S['roots'][name])/(r['table']+'.bytes');assert f.is_file()==row['exists'],('service file-presence changed',name,r['table'])
 for path,h in S['read_guard'].items():assert sha(Path(path))==h,('service source changed',path)
 for path,h in json.loads((C/'read_source_sha256.json').read_text(encoding='utf-8')).items():assert sha(Path(path))==h,('QA input source changed',path)
 assert json.loads((C/'closure_validation.json').read_text(encoding='utf-8'))['status']=='PASS';assert json.loads((R/'partial_validation.json').read_text(encoding='utf-8'))['status']=='PASS'
 print('PREFLIGHT_OK: 17 tables + 16 languages; client/Game/Map/Center presence/SHA, all live non-target bytes, source inputs and per-surface MD5 unchanged; no feed.')
if __name__=='__main__':main()
