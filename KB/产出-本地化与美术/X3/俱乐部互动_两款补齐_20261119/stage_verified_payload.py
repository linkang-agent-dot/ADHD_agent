"""Copy and explicitly stage only the final 40 resource files into our isolated df WT."""
from pathlib import Path
import json,subprocess,shutil,hashlib,re
R=Path(__file__).parent;W=Path(r'E:\x3p-wt-club-two-skins-df-20261119')
def git(*args):
    return subprocess.check_output(['git','-C',str(W),*args],encoding='utf-8').strip()
assert git('branch','--show-current')=='fix/club-two-skins-df-20261119'
assert git('diff','--cached','--name-only')==''
assert json.loads((R/'payload_validation.json').read_text('utf-8'))['failed']==0
paths=json.loads((R/'payload_expected_files.json').read_text('utf-8'));assert len(paths)==40
for rel in paths:
    assert not git('ls-tree','HEAD','--',rel),('already tracked',rel)
    assert not (W/rel).exists(),('unowned existing file',rel)
for rel in paths:
    dest=W/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(R/'payload'/rel,dest)
subprocess.run(['git','-C',str(W),'add','--',*paths],check=True)
assert sorted(git('diff','--cached','--name-only').splitlines())==sorted(paths)
evidence=[]
for rel in paths:
    data=(W/rel).read_bytes();original=(R/'payload'/rel).read_bytes();assert data==original
    staged=subprocess.check_output(['git','-C',str(W),'show',':'+rel])
    if not rel.endswith('.meta'):
        pointer=staged.decode('ascii');sha=hashlib.sha256(data).hexdigest()
        assert 'version https://git-lfs.github.com/spec/v1' in pointer and 'oid sha256:'+sha in pointer
        assert f'size {len(data)}' in pointer
        evidence.append({'path':rel,'sha256':sha,'size':len(data),'lfs_pointer_verified':True})
    else:
        assert re.search(rb'guid: ([a-f0-9]{32})',staged)[1]==re.search(rb'guid: ([a-f0-9]{32})',data)[1]
(R/'staged_payload_validation.json').write_text(json.dumps({'branch':git('branch','--show-current'),'base':git('rev-parse','HEAD'),'staged_files':paths,'lfs_assets':evidence,'count':40},ensure_ascii=False,indent=2),encoding='utf-8')
print('staged exactly40 files; all20 LFS pointers equal actual payload SHA/size; meta GUIDs retained')
