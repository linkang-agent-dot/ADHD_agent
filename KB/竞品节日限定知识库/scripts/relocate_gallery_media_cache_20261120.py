"""Copy/hash media to C:, preserve original D: trees, alias original read paths.

No deletion. This is storage only: public URLs, HTML bytes and source GIFs stay
unchanged. Junction creation is done separately in native PowerShell after copy.
"""
import hashlib,json,os,shutil
from pathlib import Path
from datetime import datetime
from gallery_external_media import sha
A=Path(__file__).resolve().parent.parent/'美术资产';C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
backing=A/'网页媒体缓存_01a1ef08';media=backing/'media';media.mkdir(parents=True,exist_ok=True)
sources=[C/'media',C/'demo/media'];files={};before=sha(C/'demo/index.html')
for source in sources:
 assert source.is_dir() and not source.is_symlink() and not source.is_junction(),source
 for root,dirs,names in os.walk(source,followlinks=False):
  for name in dirs:assert not (Path(root)/name).is_symlink() and not (Path(root)/name).is_junction()
  for name in names:
   p=Path(root)/name;assert p.is_file() and not p.is_symlink()
   rel=p.relative_to(source);h=sha(p)
   if str(rel) in files:assert files[str(rel)]['sha256']==h
   else:files[str(rel)]={'sha256':h,'bytes':p.stat().st_size,'source':str(p)}
total=sum(r['bytes'] for r in files.values());assert shutil.disk_usage('C:/').free>total+5*2**30
copied=0
for rel,row in files.items():
 dst=media/rel;dst.parent.mkdir(parents=True,exist_ok=True)
 if dst.exists():assert sha(dst)==row['sha256'],dst
 else:shutil.copyfile(row['source'],dst);assert sha(dst)==row['sha256'];copied+=1
assert sha(C/'demo/index.html')==before
receipt={'phase':'COPY_HASH_PASS_JUNCTION_PENDING','at':datetime.now().astimezone().isoformat(),'sources':list(map(str,sources)), 'backing':str(media),
 'files':len(files),'bytes':total,'new_copied_files':copied,'index_sha256_before':before,'deletions':0,'originals_retained':True,
 'backup_names':['media_before_C_backing_20261120','media_before_C_backing_20261120'],'file_hashes':files}
(A/'图库媒体缓存迁移_无删除_20261120.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in receipt.items() if k!='file_hashes'},ensure_ascii=False))
