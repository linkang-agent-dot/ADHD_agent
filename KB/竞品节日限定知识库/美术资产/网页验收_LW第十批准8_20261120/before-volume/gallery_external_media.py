"""Only gamelab-skin-library_c201 has user approval for external media (11-19).

Keep original bytes. Content hashes make same-URL deployment cache-safe; key
directories retain provenance. Hard links avoid another copy on the scarce D:.
"""
import hashlib
import json
import mimetypes
import os
import re
import shutil
from pathlib import Path

CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
METADATA_BACKING=Path(r'E:\KB_归档\竞品图库_元数据分片_20261120\metadata')

def checked_media_path(root,url):
    """Only the registered JSON shard alias may leave the original media root."""
    assert re.fullmatch(r'media/(?:metadata/)?[A-Za-z0-9_-]+/[a-f0-9]{64}\.(?:gif|png|jpg|jpeg|webp|mp4|json)',url),url
    path=Path(root)/url
    if url.startswith('media/metadata/'):
        assert url.endswith('.json') and path.resolve().is_relative_to(METADATA_BACKING.resolve()),url
    else:assert path.resolve().is_relative_to((Path(root)/'media').resolve()),url
    return path

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):h.update(block)
    return h.hexdigest()

class MediaStore:
    def __init__(self):
        self.rows={};self.paths={}

    def add(self,path,key,expected=None,mime=None):
        path=Path(path);assert path.is_file(),path
        digest=self.paths.get(str(path))
        if not digest:digest=sha(path);self.paths[str(path)]=digest
        if expected:assert digest==expected,(key,path)
        if digest not in self.rows:
            ext=path.suffix.lower();assert ext in {'.gif','.png','.jpg','.jpeg','.webp','.mp4'},path
            safe=re.sub(r'[^A-Za-z0-9_-]','_',key)
            url=f'media/{safe}/{digest}{ext}'
            for root in [CACHE,CACHE/'demo']:
                destination=root/url;destination.parent.mkdir(parents=True,exist_ok=True)
                if destination.exists():assert sha(destination)==digest,destination
                else:
                    try:os.link(path,destination)
                    except OSError:shutil.copyfile(path,destination)
                    assert sha(destination)==digest,destination
            self.rows[digest]={'url':url,'sha256':digest,'bytes':path.stat().st_size,
                               'mime':mime or mimetypes.guess_type(path.name)[0], 'keys':[]}
        row=self.rows[digest]
        if key not in row['keys']:row['keys'].append(key)
        return digest,{k:row[k] for k in ['url','sha256','bytes','mime']}

    def write_manifest(self):
        manifest={'schema':'gallery_external_media_v1','scope':'gamelab-skin-library_c201 only; 2026-11-19 user approval',
                  'count':len(self.rows),'total_bytes':sum(r['bytes'] for r in self.rows.values()),'files':list(self.rows.values())}
        for root in [CACHE,CACHE/'demo']:
            (root/'media-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
        return manifest

    def evidence(self,key,fields):
        content=json.dumps(fields,ensure_ascii=False,separators=(',',':')).encode('utf-8')
        digest=hashlib.sha256(content).hexdigest()
        safe=re.sub(r'[^A-Za-z0-9_-]','_',key)
        url=f'media/{safe}/{digest}.json'
        source=CACHE/url;source.parent.mkdir(parents=True,exist_ok=True)
        if source.exists():assert sha(source)==digest
        else:source.write_bytes(content)
        destination=CACHE/'demo'/url;destination.parent.mkdir(parents=True,exist_ok=True)
        if not destination.exists():os.link(source,destination)
        assert sha(destination)==digest
        self.rows[digest]={'url':url,'sha256':digest,'bytes':len(content),'mime':'application/json','keys':[key]}
        return {'detail_data_url':url,'detail_data_sha256':digest}

    def metadata(self,key,fields):
        content=json.dumps(fields,ensure_ascii=False,separators=(',',':')).encode('utf-8')
        digest=hashlib.sha256(content).hexdigest();safe=re.sub(r'[^A-Za-z0-9_-]','_',key)
        url=f'media/metadata/{safe}/{digest}.json'
        source=checked_media_path(CACHE,url);source.parent.mkdir(parents=True,exist_ok=True)
        if source.exists():assert sha(source)==digest
        else:source.write_bytes(content)
        destination=checked_media_path(CACHE/'demo',url)
        assert destination.is_file() and sha(destination)==digest
        self.rows[digest]={'url':url,'sha256':digest,'bytes':len(content),'mime':'application/json','keys':[key]}
        return {'url':url,'sha256':digest,'bytes':len(content)}
