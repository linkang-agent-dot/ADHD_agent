import argparse,hashlib,json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('target',nargs='?',default='master',choices=['master','dev']);a=ap.parse_args()
WT=Path(fr'D:\x3p-wt-bf-df-sync-{a.target}-20261112')
inv=json.loads((HERE/'source_mrs.json').read_text(encoding='utf-8'))
allowed={f for m in inv['mrs'] for f in m['files']}
allowed.discard('client/Assets/Scripts/CSShared/Common/Version/VersionControl.cs')
protocol=HERE/f'{a.target}_protocol_regeneration.json'
if protocol.is_file():
    proof=json.loads(protocol.read_text(encoding='utf-8'))
    assert proof.get('applied') and proof.get('official_compare_after')==[] and proof.get('canonical_idempotent')
    allowed.add('client/Assets/Scripts/CSShared/Common/Version/VersionControl.cs')
def git(*args):return subprocess.check_output(['git','-C',str(WT),*args])
assert git('branch','--show-current').decode().strip()==f'feature/bf-df-sync-{a.target}-20261112'
for f in sorted(allowed):
    # Only included existing and newly created source files. No broad add of generated exports.
    if not (WT/f).is_file():
        assert not (HERE/f'non_tsv_{a.target}/final'/f).exists(),'changed source file missing:'+f
        git('cat-file','-e','HEAD:'+f)  # unchanged tracked file may be intentionally sparse
paths=sorted(f for f in allowed if (WT/f).is_file())
for i in range(0,len(paths),40):git('add','--sparse','--',*paths[i:i+40])
staged=git('diff','--cached','--name-only','-z').decode().split('\0');staged=[x for x in staged if x]
assert set(staged)<=allowed,(set(staged)-allowed)
lfs=json.loads((HERE/('resource_preflight.json' if a.target=='master' else 'dev_resource_preflight.json')).read_text(encoding='utf-8'))['lfs']
for i in range(0,len(lfs),20):git('lfs','checkout',*[x['file'] for x in lfs[i:i+20]])
for x in lfs:
    b=(WT/x['file']).read_bytes();assert len(b)==x['size'] and hashlib.sha256(b).hexdigest()==x['oid'],x['file']
actual=(WT/'client/Assets/Scripts/CSShared/Common/Cfg/CfgProtoTextEx.cs').read_bytes()
generated=Path(fr'D:\X3Export\bf-df-sync-{a.target}-20261112-r1\CfgProtoTextEx.cs').read_bytes()
assert actual==generated,'generated CfgProtoTextEx differs from promoted source'
base=inv['tips']['dev'] if a.target=='dev' else 'fc3f9aa1f5390641bba64041739cefe6532a0353'
net=[p for p in git('diff','--cached','--name-only','-z',base).decode().split('\0') if p]
assert set(net)<=allowed,(set(net)-allowed)
(HERE/f'{a.target}_staged_files.json').write_text(json.dumps({'count':len(net),'files':net,'actual_staged_files':staged,'generated_CfgProtoTextEx_match':True,'LFS_materialized_verified':len(lfs),'protocol_version_generated':protocol.is_file()},ensure_ascii=False,indent=2),encoding='utf-8')
print('actual staged',len(staged),'net scoped files',len(net),'LFS verified',len(lfs),'official CfgProtoTextEx exact match')
