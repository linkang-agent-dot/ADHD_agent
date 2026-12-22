"""W3 preparation: GET iGame and read pinned Git tables only. No write APIs."""
import csv
import datetime as dt
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT=Path(__file__).resolve().parent
W2=ROOT.parent/'W2_iGame提单_证据_20261119'
spec=importlib.util.spec_from_file_location('w2_read',W2/'collect_readonly.py')
read=importlib.util.module_from_spec(spec)
spec.loader.exec_module(read)

def save(name,value):
    (ROOT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')

def table(sha,name,branch):
    raw=subprocess.check_output(['git','-C',str(read.REPO),'show',f'{sha}:gdconfig/tsv/{name}.tsv'])
    (ROOT/f'{branch}_{name}.tsv').write_bytes(raw)
    rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
    return [dict(zip(rows[5],r)) for r in rows[6:] if r and r[0].isdigit()]

if __name__=='__main__':
    dropdown=read.get('/ark/game_info/brief_maps')
    save('dropdown_raw.json',dropdown)
    assert isinstance(dropdown['data'],list)
    selectable={str(r['id']) for r in dropdown['data']}
    orders=[]
    for page in range(1,20):
        res=read.get(f'/ark/activity/list?pageIndex={page}&pageSize=300')
        assert isinstance(res['data'],list)
        save(f'orders_page{page}.json',res)
        orders.extend(res['data'])
        if len(res['data'])<300:break
    assert len({r['id'] for r in orders})==len(orders)
    save('orders_all.json',orders)
    names=['ActvOnline__ActvOnline','ActvOnline__ActvGroupSchedule','Server__Server','TimeCycle__TimeCycle','ActvPack__ActvPack','Pack__Pack','Reward__Reward','Item__Item']
    refs={}
    tables={}
    for branch in ['master','dev_festival','dev','audit-2026-11-18']:
        sha=read.git('rev-parse','origin/'+branch).strip()
        assert read.git('ls-remote','origin','refs/heads/'+branch).split()[0]==sha
        refs[branch]=sha
        tables[branch]={n:table(sha,n,branch) for n in names}
    save('tables.json',tables)
    baseline=json.loads((W2/'source_snapshot.json').read_text(encoding='utf-8'))['baseline']
    masters={r['ID']:r for r in tables['master']['Server__Server']}
    audit={r['ID']:r for r in tables['audit-2026-11-18']['Server__Server']}
    kept=[s for s in baseline if s in selectable and s in masters and not masters[s]['MergeTo'].strip()]
    removed=[{'id':s,'mergeTo':masters.get(s,{}).get('MergeTo'),'in_dropdown':s in selectable} for s in baseline if s not in kept]
    assert len(kept)==82 and all(not audit[s]['MergeTo'] for s in kept)
    assert all(r['mergeTo'] in kept for r in removed)
    save('source_snapshot.json',{'checked_utc':dt.datetime.now(dt.UTC).isoformat(),'refs':refs,'baseline':baseline,'servers':kept,'removed':removed,'dropdown_count':len(selectable),'orders_count':len(orders),'pages':page,'no_write_api':True})
    targets={'105609','101412','103746','103791','102818','106151','106152','103017','101051'}
    ao=tables['master']['ActvOnline__ActvOnline']
    fields=['ID','ActvName','ActvType','ContentID','IsOn','TimeController','PreviewTime','EndShowTime','CrossServerRank','RankId','GroupId','ItemRecycle','CouponRebate']
    print(json.dumps({'refs':refs,'orders':len(orders),'dropdown':len(selectable),'kept':len(kept),'removed':removed,'ao':[{k:r.get(k) for k in fields} for r in ao if r['ID'] in targets], 'groups':[r for r in tables['master']['ActvOnline__ActvGroupSchedule'] if r['MainActvID'] in targets]},ensure_ascii=False,indent=2))
