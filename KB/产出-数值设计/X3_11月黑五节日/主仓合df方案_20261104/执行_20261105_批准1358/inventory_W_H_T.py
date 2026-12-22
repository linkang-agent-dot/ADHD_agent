from pathlib import Path
import sys, json, os, collections, subprocess, hashlib
sys.path.insert(0, r'C:\ADHD_agent\KB\方法论\tools')
from x3_restore_inflight import Reader
REPO=Path(r'C:\x3-project')
OUT=Path(__file__).parent
M=json.loads(Path(r'D:\X3MainInflightPatch_01a1a18e_20261105_1231\files-sha256.json').read_text(encoding='utf-8'))
H=M['HEAD']; T='ed2f1637a098764b609bc733af2d2f75a4850f0a'
ENV=dict(os.environ, GIT_OPTIONAL_LOCKS='0')
reader=Reader(['git','-C',str(REPO)],ENV)
common=Path(subprocess.check_output(['git','-C',str(REPO),'rev-parse','--path-format=absolute','--git-common-dir'],env=ENV).decode().strip())
ov=subprocess.run(['git','-C',str(REPO),'config','--path','--get','lfs.storage'],capture_output=True,env=ENV)
storage=Path(ov.stdout.decode().strip()) if ov.returncode==0 else common/'lfs'
if not storage.is_absolute():storage=common/storage
missing=[]
def mat(raw,path,side):
    if raw and raw.startswith(b'version https://git-lfs.github.com/spec/v1\n'):
        d=dict(l.split(' ',1) for l in raw.decode().splitlines());oid=d['oid'][7:];f=storage/'objects'/oid[:2]/oid[2:4]/oid
        if not f.is_file():
            missing.append({'path':path,'side':side,'oid':oid,'size':int(d['size'])})
            return raw
        data=f.read_bytes();assert hashlib.sha256(data).hexdigest()==oid
        return data
    return raw
def norm(raw):
    return raw.replace(b'\r\n',b'\n').removeprefix(b'\xef\xbb\xbf') if raw is not None else None
rows=[]
for x in M['files']:
    path=x['path'];w=(Path(r'D:\X3MainInflightBackup_01a1a18e_20261105_1221\files')/path).read_bytes()
    h=mat(reader.get(H+':'+path),path,'H');t=mat(reader.get(T+':'+path),path,'T');nw,nh,nt=norm(w),norm(h),norm(t)
    status='baseline_equivalent' if nw==nh else 'absorbed_in_T' if nw==nt else 'W_unique' if nh==nt else 'both_changed'
    rows.append({'path':path,'status':status,'W_status':x['status'],'W_sha256':x['sha256'],
                 'H_sha256':hashlib.sha256(h).hexdigest() if h is not None else None,
                 'T_sha256':hashlib.sha256(t).hexdigest() if t is not None else None,
                 'feature_named_path':any(k in path.lower() for k in ['slotmachine','giftcoupon']),
                 'feature_tokens_in_W':any(z in w for z in [b'SlotMachine',b'GiftCoupon',b'slotMachineData']) if Path(path).suffix.lower() in ['.cs','.proto','.tsv','.def'] else False})
reader.close()
report={'H':H,'T':T,'counts':dict(collections.Counter(r['status'] for r in rows)),'rows':rows,'missing_lfs':missing}
(OUT/'W_H_T_inventory.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report['counts']));print('missing_lfs',len(missing))
for r in rows:
    if r['status'] in ['both_changed','W_unique'] and (r['status']=='both_changed' or Path(r['path']).suffix.lower() in ['.cs','.proto','.def','.tsv']):
        print(r['status'],r['path'],'FEATURE',r['feature_named_path'],r['feature_tokens_in_W'])
