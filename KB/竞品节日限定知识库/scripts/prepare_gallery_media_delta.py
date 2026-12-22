"""Scan and stage only files absent from the current server media manifest."""
import argparse,json,re,urllib.request
from pathlib import Path
from gallery_external_media import sha,checked_media_path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,default=A/'网页验收_LW6与LZ轻量11_20261119');ap.add_argument('--name',default='lw-lz-media-delta-20261119');args=ap.parse_args();E=args.evidence_dir
assert re.fullmatch(r'[a-zA-Z0-9_-]+',args.name)
with urllib.request.urlopen('https://demo.tap4fun.com/gamelab-skin-library_c201/media-manifest.json',timeout=30) as r:old_bytes=r.read()
old=json.loads(old_bytes);(E/'server-media-manifest-before.json').write_bytes(old_bytes)
current=json.loads((C/'demo/media-manifest.json').read_text(encoding='utf-8'));by_url={r['url']:r['sha256'] for r in old['files']}
delta=[r for r in current['files'] if by_url.get(r['url'])!=r['sha256']]
from gallery_media_volumes import STATE,read as read_volume_state
if STATE.exists():
 volume_state=read_volume_state(STATE)
 delta=[r for r in current['files'] if not volume_state['files'][r['sha256']]['uploaded']]
assert delta
pattern=re.compile(r'''(?i)(?:token|api[_-]?key|secret|password|passwd|auth[_-]?key)["']?\s*[:=]\s*["'][^"']{8,}["']''')
for row in delta:
 p=checked_media_path(C/'demo',row['url']);assert sha(p)==row['sha256']
 if row['mime']=='application/json':assert not pattern.search(p.read_text(encoding='utf-8')),p
for p in [C/'demo/index.html',C/'demo/media-manifest.json']:assert not pattern.search(p.read_text(encoding='utf-8')),p
listing=C/(args.name+'.txt');listing.write_text('\n'.join([r['url'] for r in delta]+['media-manifest.json'])+'\n',encoding='utf-8')
result={'result':'PASS','files':delta,'file_count':len(delta),'new_bytes':sum(r['bytes'] for r in delta),'list':str(listing),'server_original_files':len(old['files']),'current_files':len(current['files'])}
(E/'media-deployment-plan.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='files'}))
