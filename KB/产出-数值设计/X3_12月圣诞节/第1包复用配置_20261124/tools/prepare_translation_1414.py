"""Read current scope, source translations and alias ownership without rewriting source."""
from pathlib import Path
import csv,io,json,re,subprocess
P=Path(__file__).resolve().parent.parent
OUT=P/'translation_1414';OUT.mkdir(exist_ok=True)
WT=Path('D:/X3Worktrees/xmas-pkg1-reuse-20261124-b')
M=json.loads((P/'clone_manifest.json').read_text(encoding='utf-8'))
def git(*a):return subprocess.check_output(['git','-C',str(WT),*a])
assert git('branch','--show-current').decode().strip()=='feature/xmas-pkg1-reuse-df-20261124-b'
path='gdconfig/tsv/i18n/Text__Text.tsv'
def parse(raw):
    rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''),delimiter='\t'))
    mapping={k:(i,r) for i,r in enumerate(rows[3:],3) if r and r[0] for k in r[0].split('|')}
    return rows,mapping
rows,now=parse((WT/path).read_bytes());oldrows,old=parse(git('show',M['base']+':'+path))
langs=rows[0][4:19];scope=set(now)-set(old);assert len(scope)==312
pending=json.loads((P/'i18n_本包新增待翻.json').read_text(encoding='utf-8'))
prov={(r['table'],r['new']):r['source'] for r in M['provenance']}
result=[]
for num,item in enumerate(pending['items']):
    key=item['key'].split('|')[0];idx,r=now[key];allkeys=r[0].split('|');newkeys=[k for k in allkeys if k in scope];foreign_keys=[k for k in allkeys if k not in scope]
    source=None
    for k in newkeys:
        match=re.fullmatch(r'TXT_([^_]+)_(.+)_(\d+)',k)
        if not match:continue
        table,field,rid=match.groups();source_id=prov.get((table,rid))
        sk=f'TXT_{table}_{field}_{source_id}'
        if source_id and sk in old:
            sr=old[sk][1];source={'key':sk,'cn':sr[3],**dict(zip(langs,(sr+['']*19)[4:19]))};break
    x=dict(item,index=num,current_row=idx,newkeys=newkeys,old_shared_keys=foreign_keys,source=source)
    result.append(x)
(OUT/'prepared.json').write_text(json.dumps({'base_head':git('rev-parse','HEAD').decode().strip(),'mother':M['base'],'langs':langs,'scope':sorted(scope),'items':result},ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='')
for x in result:
    source=x['source']
    print(x['index'],x['cn'][:55],' <- ',source['cn'][:55] if source else 'NO SOURCE','split_old',len(x['old_shared_keys']))
print('pending rows',len(result),'aliases',sum(len(x['newkeys'])for x in result),'shared_rows_to_isolate',sum(bool(x['old_shared_keys'])for x in result))
