"""Read-only SS ownership/native-evidence preflight for a third production window."""
import hashlib,json,re
from datetime import datetime
from pathlib import Path
ROOT=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\交付暂存\A主城_20261119')
OUT=ROOT/'SS_01a1f6a7'

def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))

def main():
    OUT.mkdir(exist_ok=True)
    front=ROOT/'SS_01a1f316'
    paths={'mapping':front/'加载映射总账.json','front193':front/'本窗193_范围与进度.json',
           'back111':ROOT/'SS_后半_01a1f32a/范围与进度.json','approved10':front/'leader已批_首10_0754/manifest.json'}
    data={k:read(p) for k,p in paths.items()}
    for key,value in data.items():
        print('SHAPE',key,type(value).__name__,list(value)[:24])
        if isinstance(value.get('records'),list) and value['records']:print('FIRST_RECORD_FIELDS',key,list(value['records'][0])[:35])
    mapping=data['mapping']['records']
    all_ids={str(r['id']) for r in mapping}
    front_ids={str(v) for v in data['front193']['ids']}
    b=data['back111'];back_ids={str(r['id']) for r in b['records']}
    approved={str(v) for v in data['approved10']['ids']}
    overlaps={'front_back':sorted(front_ids&back_ids),'front_approved':sorted(front_ids&approved),'back_approved':sorted(back_ids&approved)}
    unassigned=sorted(all_ids-front_ids-back_ids-approved)
    result={'at':datetime.now().astimezone().isoformat(),'counts':{'mapping':len(all_ids),'front':len(front_ids),'back':len(back_ids),'approved':len(approved)},
        'unassigned_ids':unassigned,'overlaps':overlaps,'source_files':{k:{'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for k,p in paths.items()},
        'production_started':False,'claimed_ids':[],'status':'await_exact_owner_transfer' if not unassigned else 'unassigned_scope_requires_native_check',
        'coordination':'10:58已向完整UUID 01a1f316-d2da-7420-be35-e7b1cfa90582及01a1f32a-4bea-7b42-981d-5548556a8442排入精确未录ID让渡协调，未以历史无job栏当新认领依据。'}
    (OUT/'认领前分工核验.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print('SCOPE',json.dumps(result,ensure_ascii=False)[:1800])
    jobs=[{k:r.get(k) for k in r if re.search(r'id|job|native|state|capture|status',k,re.I)} for r in b['records']]
    print('BACK_NATIVE_SAMPLES',json.dumps(jobs[:4],ensure_ascii=False)[:4500])

if __name__=='__main__':main()
