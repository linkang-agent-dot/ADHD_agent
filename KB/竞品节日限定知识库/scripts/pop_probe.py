"""Inspect POP Epoch table snapshots; do not silently merge tables_hot."""
import json
from pathlib import Path
BASE=Path('D:/gamelab_cache/popepoch/probe_20261116')
def rows(name):
    data=json.loads((BASE/'tables'/f'{name}.json').read_text(encoding='utf-8'))
    assert isinstance(data,list)
    return data
def table(name):
    return {str(r['id']):r for r in rows(name)}
def language():
    return json.loads((BASE/'lang/zh-cn.json').read_text(encoding='utf-8'))
def show(label,value,limit=1600):
    print(label,json.dumps(value,ensure_ascii=False)[:limit])
if __name__=='__main__':
    l=language()
    for n in ['HeroSkinSpec','WifeSkinSpec','PlayerSkinSpec','ItemSpec']:
        for r in rows(n):
            refs={k:l[v] for k,v in r.items() if isinstance(v,str) and k in ['name','desc','source'] and v in l}
            if any(any(t in v for t in ['万圣','圣诞','感恩','新春','春节','限定']) for v in refs.values()):
                show(n,{k:r.get(k) for k in ['id','item','hero_id','type','activity_id','name','desc','item_type','param1','param2','effective_time','is_time_limit']}|{'text':refs},1200)
