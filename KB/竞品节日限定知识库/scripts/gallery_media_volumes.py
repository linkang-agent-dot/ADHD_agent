"""Non-destructive same-origin media volumes for the existing c201 gallery."""
import hashlib,json,re
from datetime import datetime
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';STATE=Path('D:/gamelab_cache/skin_gallery_storage_20261120/active_media_registry/media-volumes.json')
C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
SITE='https://demo.tap4fun.com/gamelab-skin-library_c201/'
SOFT_LIMIT=2_400_000_000
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,d):Path(p).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def volume_name(number):
 display=f'gamelab-skin-library-media-{number:02d}'
 return display+'_'+hashlib.md5(display.encode()).hexdigest()[:4]
def validate_public_url(url,digest,volumes):
 canonical=r'(?:media/(?:metadata/)?|media_d/)[A-Za-z0-9_-]+/'+re.escape(digest)+r'\.(?:gif|png|jpg|jpeg|webp|mp4|json)'
 return bool(re.fullmatch(canonical,url) or any(re.fullmatch('/'+re.escape(v['name'])+'/'+canonical,url) for v in volumes))
def bind_manifest(manifest):
 if not STATE.exists():return manifest
 state=read(STATE);files=state['files'];volumes=state['volumes']
 for row in manifest['files']:
  digest=row['sha256'];assert re.fullmatch('[a-f0-9]{64}',digest)
  if digest not in files:
   active=volumes[-1] if volumes else None
   if not active or active['assigned_bytes']+row['bytes']>SOFT_LIMIT:
    number=len(volumes)+2;active={'id':number,'name':volume_name(number),'assigned_bytes':0};volumes.append(active)
   public='/'+active['name']+'/'+row['url'];active['assigned_bytes']+=row['bytes']
   files[digest]={'sha256':digest,'url':row['url'],'public_url':public,'volume':active['name'],'bytes':row['bytes'],'uploaded':False}
  entry=files[digest];assert entry['bytes']==row['bytes']
  if entry['url']!=row['url']:
   pending_D_fix=(entry['url'].startswith('media/d_binary_') and row['url'].startswith('media_d/binary_')) or (entry['url'].startswith('media/d_meta_') and row['url'].startswith('media_d/meta_'))
   assert not entry['uploaded'] and pending_D_fix,'Published media URLs are immutable'
   entry['url']=row['url'];entry['public_url']='/'+entry['volume']+'/'+row['url']
  row['public_url']=entry['public_url'];row['volume']=entry['volume']
  assert validate_public_url(row['public_url'],digest,volumes)
 state['updated_at']=datetime.now().astimezone().isoformat();write(STATE,state)
 manifest['volume_routes']={r['sha256']:r['public_url'] for r in manifest['files'] if r['public_url']!=r['url']}
 manifest['volumes']=[{'name':v['name'],'id':v['id'],'assigned_bytes':v['assigned_bytes']} for v in volumes]
 manifest['scope']='c201 gallery and its same-origin media-only volumes; existing company-login setting retained'
 return manifest
def public_media_url(url,manifest):
 digest=Path(url).stem
 return manifest.get('volume_routes',{}).get(digest,url)
def make_volume_index(name):
 from prepare_skin_demo import GATE
 directory=STATE.parent/'volume-sites'/name;directory.mkdir(parents=True,exist_ok=True)
 page='<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>竞品外显资源图库</title>'+GATE+'</head><body><p>正在返回图库…</p><script>window.companyLoginReady.then(function(ok){if(ok)location.replace('+json.dumps(SITE)+');});</script></body></html>'
 p=directory/'index.html';raw=page.encode('utf-8')
 if not p.exists() or p.read_bytes()!=raw:p.write_bytes(raw)
 return p
def mark_uploaded(rows):
 state=read(STATE)
 for row in rows:
  entry=state['files'][row['sha256']];assert entry['public_url']==row['public_url'];entry['uploaded']=True
 write(STATE,state)
