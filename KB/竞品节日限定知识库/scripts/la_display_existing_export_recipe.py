from la_display_fetch import fetch,ROOT
import json,tarfile
rows=json.loads((ROOT/'directories/local_work.json').read_text(encoding='utf-8'))['items'];f=next(x for x in rows if x['name']=='la_scripts.tgz');p=fetch('download','tools/la_scripts.tgz',parse=False,url=f['url']);print('bytes',p.stat().st_size)
with tarfile.open(p) as t:
 a=[m for m in t.getmembers() if m.isfile()];print([m.name for m in a][:100])
 for m in a:
  if any(s in m.name.lower() for s in ['rip','unity','scene']):
   b=t.extractfile(m).read();out=ROOT/'tools/source'/m.name;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(b);print('SELECTED',m.name,len(b))
