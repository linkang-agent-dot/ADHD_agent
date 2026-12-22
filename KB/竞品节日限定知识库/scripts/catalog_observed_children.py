"""Catalog one level of already observed gamelab directories, without downloading source files."""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ap=argparse.ArgumentParser(__doc__)
ap.add_argument('--project',required=True)
ap.add_argument('--seed',type=Path,required=True)
ap.add_argument('--out-dir',type=Path,required=True)
ap.add_argument('--match',required=True)
ap.add_argument('--reuse',type=Path,nargs='*',default=[])
args=ap.parse_args()
root=Path(__file__).resolve().parent.parent
out=args.out_dir.resolve(); assert out.is_relative_to((root/'evidence').resolve())
out.mkdir(parents=True,exist_ok=True)
seed=json.loads(args.seed.read_text(encoding='utf-8'))
prefix='/api/game-files/'+args.project+'/'
assert seed['url'].startswith(prefix)
pattern=re.compile(args.match,re.I)
cache={}
for path in args.reuse:
    data=json.loads(path.read_text(encoding='utf-8'))
    cache[data['url'].rstrip('/')]=(path,data)
directories=[r for r in seed['items'] if r['dir']]
assert len(directories)<=100
sources=[]; matches=[]; pending=[]; files_read=0
for i,entry in enumerate(directories,1):
    assert entry['url'].startswith(prefix)
    url=entry['url'].rstrip('/')
    if url in cache:
        path,data=cache[url]
    else:
        safe=re.sub(r'[^A-Za-z0-9_-]','_',entry['name'])
        path=out/(f'{i:03d}_'+safe+'.json')
        if not path.exists():
            result=subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('gamelab_read.py')),
                'list',args.project,url[len(prefix):],'--out',str(path)],capture_output=True,text=True,encoding='utf-8')
            if result.returncode:
                raise RuntimeError('Directory listing failed: '+entry['name']+' '+result.stderr[:400])
        data=json.loads(path.read_text(encoding='utf-8'))
        assert data['url'].rstrip('/')==url
    sources.append(str(path))
    for child in data['items']:
        if child['dir']:
            pending.append(child)
        else:
            files_read+=1
            if pattern.search(child['name']):matches.append(child)
    if i%10==0:print(json.dumps({'directories_done':i,'total':len(directories)},ensure_ascii=False),flush=True)
result={'project':args.project,'seed':str(args.seed),'directory_sources':sources,'files_indexed':files_read,
        'match':args.match,'matches':matches,'subdirectories_not_traversed':pending,
        'scope':'one level of observed directories; index API only, no source-file or game-server requests'}
(out/'catalog.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'directories':len(sources),'files_indexed':files_read,'matches':len(matches),
                  'pending_subdirectories':len(pending),'catalog':str(out/'catalog.json')},ensure_ascii=False))
print('\n'.join(r['name'] for r in matches[:45]))
