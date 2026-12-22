"""Prepare an observed gamelab split-APK set in D cache, serially; never handles a key."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ap=argparse.ArgumentParser(__doc__)
ap.add_argument('--index',type=Path,required=True)
ap.add_argument('--manifest',type=Path,required=True)
ap.add_argument('--out',type=Path,required=True)
args=ap.parse_args()
assert args.out.resolve().is_relative_to(Path('D:/gamelab_cache').resolve())
source=json.loads(args.manifest.read_text(encoding='utf-8'))
entries=json.loads(args.index.read_text(encoding='utf-8'))['items']
files=source['files'];assert isinstance(files,list) and files
args.out.mkdir(parents=True,exist_ok=True)
checked=[]
for item in files:
    name=item['file'];assert Path(name).name==name and name.endswith('.apk')
    matches=[r for r in entries if r['name']==name and r['dir'] is False]
    assert len(matches)==1,'Not one observed APK URL: '+name
    path=args.out/name
    if not path.exists():
        subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('gamelab_read.py')),
            'file',matches[0]['url'],'--out',str(path)],check=True)
    assert path.stat().st_size==item['size'],name+' size mismatch; retained for inspection'
    with path.open('rb') as f:md5=hashlib.file_digest(f,'md5').hexdigest()
    assert md5==item['md5'],name+' source digest mismatch; retained for inspection'
    with path.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    checked.append({'file':name,'path':str(path),'bytes':path.stat().st_size,
                    'gamelab_url':matches[0]['url'],'source_md5':md5,'sha256':sha})
(args.out/'apk-inputs.sha256').write_bytes(''.join(r['sha256']+'  '+r['file']+'\n' for r in checked).encode('ascii'))
proof={'package':source['package'],'version':source['version'],'versionCode':source['versionCode'],
       'files':checked,'bytes':sum(r['bytes'] for r in checked),
       'scope':'byte identity to observed gamelab package manifest; not active server/hotfix version proof'}
(args.out.parent/'apk-set-evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'package':proof['package'],'version':proof['version'],'files':len(checked),'bytes':proof['bytes']},ensure_ascii=False))
