"""Read-only frozen Git evidence for the new-SKU design; no checkout or config edits."""
from pathlib import Path
import csv,io,json,subprocess
ROOT=Path(__file__).resolve().parent
REPO=r'C:\x3-project'
TABLES=['Pack__Pack','Pack__PackPrice','Reward__Reward','Item__Item','ActvOnline__ActvOnline','ActvOnline__ActvGroup',
        'ActvTask__ActvTask','ActvScore__ActvScore','ActvScore__ActvScoreTask','ActvScore__ActvScoreTaskGroup',
        'ActvScore__ActvScoreGroup','TaskType__TaskType','TimeCycle__TimeCycle','Pack__WeekSpecial']
def git(*args):return subprocess.check_output(['git','-C',REPO,*args])
def parse(data):
    rows=list(csv.reader(io.StringIO(data.decode('utf-8-sig')),delimiter='\t'))
    assert len(rows)>6
    return rows[5],[dict(zip(rows[5],r)) for r in rows[6:] if r and r[0].isdigit()]
result={'refs':{},'tables':{},'id_sets':{}}
for branch in ['dev','dev_festival','qa']:
    sha=git('rev-parse','origin/'+branch).decode().strip();result['refs'][branch]=sha
    result['id_sets'][branch]={}
    for name in TABLES:
        headers,rows=parse(git('show',sha+':gdconfig/tsv/'+name+'.tsv'))
        key=headers[0]
        result['id_sets'][branch][name]=[r[key] for r in rows]
        if name=='Reward__Reward':result['id_sets'][branch][name+':RewardID']=sorted({r['RewardID'] for r in rows})
        if branch=='dev_festival':result['tables'][name]={'headers':headers,'rows':rows}
(ROOT/'evidence.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
for name,t in result['tables'].items():print(name,len(t['rows']),t['headers'][:58])
print('refs',result['refs'])
