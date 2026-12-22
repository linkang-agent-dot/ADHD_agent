"""Cached original Unity objects only; no source writes, images, or HTTP."""
import hashlib,zipfile
from pathlib import Path
from dw_multirig_batch_20261119 import CACHE,DIR,OUT,read,load

class Sources:
    def __init__(self):
        self.cabmap=read(DIR/'original_index/cab_to_bundle.json');self.loaded={}
        self.apk=zipfile.ZipFile(r'D:\gamelab_cache\_awm\20261117\darkwar_smoke\input\install_time_pack.apk')
        self.members={Path(n).name:n for n in self.apk.namelist() if not n.endswith('/')}
    def cab(self,cab):
        if cab not in self.loaded:
            bundle=self.cabmap[cab];name=Path(bundle).name
            candidates=[DIR/'raw_source'/name,OUT/'source'/name,Path(r'D:\gamelab_cache\dw_native_20261117\bundles')/name]
            path=next((p for p in candidates if p.is_file()),None)
            if path:raw=path.read_bytes();location=str(path)
            else:
                member=self.members[name];assert self.apk.getinfo(member).file_size<=4*2**20
                raw=self.apk.read(member);location=str(self.apk.filename)+'!/'+member
            env=load(raw);objects={o.path_id:o for o in env.objects};af=next(iter(objects.values())).assets_file
            self.loaded[cab]={'env':env,'objects':objects,'externals':[str(e.path).rsplit('/',1)[-1].lower() for e in af.externals],'source':{'cab':cab,'bundle':bundle,'location':location,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)}}
        return self.loaded[cab]
    def ptr(self,cab,pointer):
        target=cab if not pointer['m_FileID'] else self.cab(cab)['externals'][pointer['m_FileID']-1]
        return target,self.cab(target)['objects'][int(pointer['m_PathID'])]
    def ref(self,ref):return self.cab(ref['cab'])['objects'][int(ref['path_id'])]
    def close(self):self.apk.close()
