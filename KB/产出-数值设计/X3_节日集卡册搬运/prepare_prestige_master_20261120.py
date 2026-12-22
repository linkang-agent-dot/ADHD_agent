"""Fresh master sparse WT; transfer code with 3-way patches and TSV columns incrementally."""
import csv
import io
import os
from pathlib import Path
import subprocess

src=Path(r'D:\X3Worktrees\cardbook-prestige-20261120')
dst=Path(r'D:\X3Worktrees\cardbook-prestige-master-20261120')
base='c9f29fb577bb39ccaa5570e15187ce86cdddbcb5'
def git(root,*args,**kwargs): return subprocess.run(['git','-C',str(root),*args],check=True,**kwargs)
assert subprocess.check_output(['git','-C',str(dst),'branch','--show-current']).strip()==b'feature/cardbook-prestige-master-20261120'
git(dst,'config','--worktree','core.sparseCheckout','true')
patterns=['/server/','/gdconfig/','/client/Assets/Scripts/','/client/Assets/Res/Config/','/client/Assets/Res/UI/Prefab/CardBook/UICardBookHandbook.prefab','/client/Packages/','/client/ProjectSettings/','/.agents/','/scripts/','/.githooks/','/AIDocs/common-rules*','/client/Assets/TFWConfig/','/client/Assets/TFWCore/Script/','/client/Assets/Res/MapCommon/']
env=dict(os.environ,GIT_LFS_SKIP_SMUDGE='1')
git(dst,'sparse-checkout','set','--no-cone','--stdin',input=('\n'.join(patterns)+'\n').encode(),env=env)
git(dst,'checkout','feature/cardbook-prestige-master-20261120',env=env)
# Worktree checkout may replace tracked hooks with short LFS stubs. Restore only that exact known side effect.
for path in (dst/'.githooks').glob('*'):
    if path.is_file() and path.stat().st_size<900 and b'git lfs' in path.read_bytes():
        original=subprocess.check_output(['git','-C',str(dst),'show','HEAD:.githooks/'+path.name])
        if b'git lfs' not in original or len(original)>900: path.write_bytes(original)
paths=subprocess.check_output(['git','-C',str(src),'diff','--name-only',base,'HEAD']).decode().splitlines()
code=[p for p in paths if p.endswith(('.cs','.cs.meta','.csproj')) and '/CfgProtos/' not in p]
# Copying complete df files could erase master fixes: use 3-way individual code deltas.
patch=subprocess.check_output(['git','-C',str(src),'diff','--binary',base,'HEAD','--',*code])
patchfile=Path(__file__).parent/'续册开发_20261120/master-code-transfer.patch'
patchfile.write_bytes(patch)
git(dst,'apply','--3way',str(patchfile))
# Remove the obsolete OnLoad fix already merged into master; preserve all surrounding master code.
handbook=dst/'client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs'
lines=handbook.read_bytes().splitlines(keepends=True)
markers=['克隆前补齐卡位模板的点击引用','var cardTemplate = UIHelper.GetComponent<MiniGameCardItem>','cardTemplate.TriggerListener = cardTemplate.GetComponent']
handbook.write_bytes(b''.join(line for line in lines if not any(m.encode() in line for m in markers)))
# The prefab fix is already reviewed independently; apply its exact 17-line patch, not an entire df prefab.
p='client/Assets/Res/UI/Prefab/CardBook/UICardBookHandbook.prefab'
prefabpatch=subprocess.check_output(['git','-C',str(src),'diff','--binary',base,'934d6dff73f','--',p])
if b'objectReference: {fileID: 9000000000000000001}' not in (dst/p).read_bytes():
    git(dst,'apply','--3way','-',input=prefabpatch)
def parse(path):
    raw=path.read_text(encoding='utf-8');reader=csv.reader(io.StringIO(raw),delimiter='\t');rows=[];ends=[]
    for _ in range(6): rows.append(next(reader));ends.append(reader.line_num-1)
    return raw.splitlines(),rows,ends
for name,fields,defaults in [('CardGallaryBook__CardGallaryBook.tsv',['PrestigeOpen','PrestigeMaxRounds','PrestigeBookRewards'],['0','3','[]']),('CardGallaryGroup__CardGallaryGroup.tsv',['RewardsFollowExtra'],['[]'])]:
    sl,sh,se=parse(src/'gdconfig/tsv'/name);dl,dh,de=parse(dst/'gdconfig/tsv'/name)
    assert not any(f in dh[5] for f in fields)
    columns=[sh[5].index(f) for f in fields]
    for i,end in enumerate(de): dl[end]+='\t'+'\t'.join(sh[i][c] for c in columns)
    for i in range(de[-1]+1,len(dl)):
        if dl[i].strip(): dl[i]+='\t'+'\t'.join(defaults)
    (dst/'gdconfig/tsv'/name).write_bytes(('\n'.join(dl)+'\n').encode())
name='i18n/Text__Text.tsv';sp=src/'gdconfig/tsv'/name;dp=dst/'gdconfig/tsv'/name
sl,sh,se=parse(sp);dl,dh,de=parse(dp);assert sh[5]==dh[5]
new=[line for line in sl[se[-1]+1:] if line.startswith('TXT_CardBook_Prestige_')]
assert len(new)==4
keys={line.split('\t')[0] for line in dl[de[-1]+1:]}
assert all(line.split('\t')[0] not in keys for line in new)
dp.write_bytes((dp.read_bytes().rstrip(b'\r\n')+b'\n'+'\n'.join(new).encode()+b'\n'))
print('Master code and raw-preserving TSV schema transferred. Official master export/build pending.')
