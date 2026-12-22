"""Inventory original LA skin types and exact small source files for the current three-category scope."""
import csv,hashlib,json,re,tarfile
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;BASE=Path(r'D:\gamelab_cache\last_asylum\probe_20261116')
with (BASE/'tables/mapskininfo.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
out=Path(r'D:\gamelab_cache\_awm\20261119\la_core_three\source');out.mkdir(parents=True,exist_ok=True)
selected=[];skipped=[]
with tarfile.open(BASE/'lua_src.tgz') as archive:
    for m in archive.getmembers():
        if not m.isfile() or '/._' in m.name or not m.name.endswith('.lua'):continue
        name=Path(m.name).name.lower()
        if not any(k in name for k in ['mapskin','mapemoji','marchskin','marchfx','marchtrail','drone','uav','mapemote']):continue
        if m.size>=600000:
            skipped.append({'member':m.name,'bytes':m.size,'reason':'large generated table; use already saved CSV instead'});continue
        data=archive.extractfile(m).read();p=out/m.name
        assert p.resolve().is_relative_to(out.resolve());p.parent.mkdir(parents=True,exist_ok=True)
        if p.exists():assert p.read_bytes()==data
        else:p.write_bytes(data)
        selected.append({'archive_member':m.name,'local':str(p),'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)})
result={'scope':'Source inventory only; no absence inferred outside these tables and Lua filename matches','skin_types':dict(Counter(r['type'] for r in rows)),'non_city_non_aura':[{'id':r['id'],'type':r['type'],'name':r['name'],'model':r.get('model'),'mapModel':r.get('mapModel')} for r in rows if r['type'] not in ['1','3','2','4','7']],'lua_files':selected,'skipped_large_generated_tables':skipped}
p=ROOT/'美术资产/LA_核心三类_取源盘点_20261119.json';p.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'types':result['skin_types'],'scope_rows':result['non_city_non_aura'],'lua_files':[Path(r['local']).name for r in selected],'output':str(p)},ensure_ascii=False)[:5000])
