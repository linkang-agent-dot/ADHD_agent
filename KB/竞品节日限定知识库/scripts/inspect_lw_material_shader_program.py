"""Decode only a source-audited material's original Shader for pass/uniform diagnosis."""
import argparse,hashlib,json,sys,warnings
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs');import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
ap=argparse.ArgumentParser();ap.add_argument('--audit',type=Path,required=True);args=ap.parse_args();audit=json.loads(args.audit.read_text(encoding='utf-8'))
files=[Path(r['path']) for r in audit['source_files']];assert all(hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256'] for p,r in zip(files,audit['source_files']))
env=UnityPy.load(*[str(p) for p in files]);assets={o.assets_file.name.casefold():o.assets_file for o in env.objects};mat=assets[audit['material_asset_file'].casefold()].objects[int(audit['material_path_id'])];ptr=mat.read_typetree()['m_Shader'];af=mat.assets_file
if ptr['m_FileID']:af=assets[af.externals[ptr['m_FileID']-1].path.replace('\\','/').split('/')[-1].casefold()]
shader=af.objects[ptr['m_PathID']];tree=shader.read_typetree();out=args.audit.parent/'original_shader.shader';assert not out.exists();data=shader.read();out.write_text(data.export(),encoding='utf-8')
summary={'source_shader_object_sha256':hashlib.sha256(shader.get_raw_data()).hexdigest(),'parsed_keys':list(tree.get('m_ParsedForm',{})),'export_path':str(out),'shader_name':audit['shader_name'],'object_bytes_unchanged':True}
(args.audit.parent/'shader_program_proof.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(summary))
