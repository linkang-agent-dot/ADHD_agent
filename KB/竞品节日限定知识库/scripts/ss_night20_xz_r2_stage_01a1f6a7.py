"""Preserve the failed immutable input; correct the stream compressor in a new revision."""
import shutil
from pathlib import Path
p=Path('E:/CompetitorRender/SS_01a1f6a7_20261120/rescue_pack_xz');q=p.with_name('rescue_pack_xz_r2');assert p.is_dir() and not q.exists();shutil.copytree(p,q)
f=q/'pack.py';s=f.read_text(encoding='utf-8');old="with tarfile.open(target,'w|xz',format=tarfile.USTAR_FORMAT,preset=6) as archive:";assert s.count(old)==1
s=s.replace(old,"with lzma.LZMAFile(target,'w',preset=6) as compressed, tarfile.open(fileobj=compressed,mode='w|',format=tarfile.USTAR_FORMAT) as archive:");f.write_text(s,encoding='utf-8');print(q)
