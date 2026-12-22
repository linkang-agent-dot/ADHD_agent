"""Inspect wrapped config__ JSON tables and localized seasonal item identities."""
import json
from pathlib import Path
BASE=Path('D:/gamelab_cache/palmon/probe_20261116')
def rows(name):
    data=json.loads((BASE/'tables'/f'config__{name}.json').read_text(encoding='utf-8'))
    assert isinstance(data,dict) and isinstance(data['rows'],list)
    assert data['nrows']==len(data['rows'])
    return data['rows']
def table(name):
    return {str(r['id']):r for r in rows(name)}
def language():
    return json.loads((BASE/'lang/zh_CN.json').read_text(encoding='utf-8'))
def show(label,value,limit=1500):
    print(label,json.dumps(value,ensure_ascii=False)[:limit])
if __name__=='__main__':
    l=language()
    show('halloween',rows('activity_award_halloween')[:2])
    for n in ['castle_skin','limit_activity','item']:
        for r in rows(n):
            labels={k:l[v] for k,v in r.items() if isinstance(v,str) and k in ['name','describe','description','item_name','item_describe','title'] and v in l}
            if any(any(t in v for t in ['万圣','南瓜','感恩节','圣诞']) for v in labels.values()):
                show(n,{k:v for k,v in r.items() if k in ['id','name','describe','binding','time_limit','type','title','desc','item'] }|{'text':labels})
