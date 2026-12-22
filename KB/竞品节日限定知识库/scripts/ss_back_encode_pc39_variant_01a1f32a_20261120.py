"""Reuse verified cached cp39 wheels on a free worker; source/encoder/codec unchanged."""
import argparse,json,shutil,os,hashlib
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--source',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');R=E/'导出输入/ss_back_encode_own_nexgen7_r1_pc39'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
assert a.source.resolve().is_relative_to((E/'导出输入').resolve()) and a.out.resolve().is_relative_to((E/'导出输入').resolve()) and not a.out.exists()
proof=read(R/'dependency-versions.json');assert all(sha(R/'wheels'/name)==digest for name,digest in proof['wheels'].items())
shutil.copytree(a.source,a.out,copy_function=os.link,ignore=shutil.ignore_patterns('wheels'));shutil.copytree(R/'wheels',a.out/'wheels',copy_function=os.link)
assert sha(a.source/'encode.py')==sha(a.out/'encode.py') and sha(a.source/'original_gif_codec.py')==sha(a.out/'original_gif_codec.py')
new=dict(proof,source_input=str(a.source),source_encode_sha256=sha(a.source/'encode.py'),original_gif_codec_sha256=sha(a.source/'original_gif_codec.py'),cached_dependency_proof=str(R/'dependency-versions.json'),cached_dependency_proof_sha256=sha(R/'dependency-versions.json'))
assert not (a.out/'dependency-versions.json').exists();(a.out/'dependency-versions.json').write_text(json.dumps(new,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'input':str(a.out),'cached_wheels':list(proof['wheels']),'source_or_codec_changed':False},ensure_ascii=False))
