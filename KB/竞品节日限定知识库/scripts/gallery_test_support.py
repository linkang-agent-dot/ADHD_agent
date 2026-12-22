"""Serve the exact deployed directory for external-media local acceptance."""
import atexit
import json,re,hashlib
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
from urllib.parse import urlsplit,unquote

_servers=[]
_volume_names=[]

def load_gallery_payload(target):
    """Hydrate local audit data without making browsers eagerly fetch it."""
    from gallery_external_media import checked_media_path,sha
    target=Path(target);text=target.read_text(encoding='utf-8')
    payload=json.loads(re.search(r'id="resource-data">(.*?)</script>',text,re.S).group(1))
    if payload.get('metadata_delivery'):
        records=[];pool={}
        for stub in payload['records']:
            p=checked_media_path(target.parent,stub['detail_data_url']);assert sha(p)==stub['detail_data_sha256']
            detail=json.loads(p.read_text(encoding='utf-8'));r=detail['record']
            # Audit tools can continue to inspect the routing on hydrated records.
            r.update({k:v for k,v in stub.items() if k.startswith(('detail_data_','card_data_'))})
            records.append(r);pool.update(detail['image_pool'])
        payload['records']=records;payload['image_pool']=pool
    else:
        for r in payload['records']:
            if r.get('detail_data_url'):
                p=target.parent/r['detail_data_url']
                if not p.exists():p=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\demo')/r['detail_data_url']
                assert sha(p)==r['detail_data_sha256'];r.update(json.loads(p.read_text(encoding='utf-8')))
    return payload

def wait_gallery_ready(page):
    page.wait_for_function('document.querySelector("#gallery").getAttribute("aria-busy")!=="true" && document.documentElement.dataset.galleryReady==="true"')
def navigation_body_bytes(page):
    """Read actual decoded bytes for this navigation without CDP's evictable body cache."""
    page.wait_for_function('performance.getEntriesByType("navigation")[0]?.responseEnd>0 && performance.getEntriesByType("navigation")[0].decodedBodySize>0')
    size=page.evaluate('performance.getEntriesByType("navigation")[0].decodedBodySize')
    assert isinstance(size,(int,float)) and size>0,size
    return int(size)

class QuietHandler(SimpleHTTPRequestHandler):
    def translate_path(self,path):
        from gallery_media_volumes import STATE
        clean=unquote(urlsplit(path).path)
        if _volume_names:
            for name in _volume_names:
                prefix='/'+name+'/'
                if clean.startswith(prefix):
                    relative=clean[len(prefix):]
                    if relative=='index.html' or not relative:
                        return str(STATE.parent/'volume-sites'/name/'index.html')
                    from gallery_external_media import checked_media_path
                    return str(checked_media_path(Path(self.directory),relative))
        return super().translate_path(path)
    def log_message(self,*args):pass
    def handle(self):
        try:super().handle()
        except (BrokenPipeError,ConnectionResetError,ConnectionAbortedError):pass

def gallery_url(target,online=False,verified=None):
    suffix='' if verified is None else '?verified='+('1' if verified else '0')
    if online:return 'https://demo.tap4fun.com/gamelab-skin-library_c201/'+suffix
    global _volume_names
    from gallery_media_volumes import STATE,read
    _volume_names=[v['name'] for v in read(STATE)['volumes']] if STATE.exists() else []
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(target.parent)))
    Thread(target=server.serve_forever,daemon=True).start();_servers.append(server)
    atexit.register(server.shutdown)
    return f'http://127.0.0.1:{server.server_port}/{target.name}'+suffix
