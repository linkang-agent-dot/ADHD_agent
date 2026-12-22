import csv
import io
from pathlib import Path
import subprocess

root=Path(r'D:\X3Worktrees\cardbook-prestige-master-20261120');src=Path(r'D:\X3Worktrees\cardbook-prestige-20261120')
def git(*args):return subprocess.check_output(['git','-C',str(root),*args])
assert git('branch','--show-current').strip()==b'feature/cardbook-prestige-master-20261120'
for name,extra in [('CardGallaryBook__CardGallaryBook.tsv',3),('CardGallaryGroup__CardGallaryGroup.tsv',1)]:
    old=list(csv.reader(io.StringIO(git('show','HEAD:gdconfig/tsv/'+name).decode()),delimiter='\t'))
    new=list(csv.reader(io.StringIO((root/'gdconfig/tsv'/name).read_text(encoding='utf-8')),delimiter='\t'))
    assert [row[:-extra] for row in new]==old,'Master existing cells changed: '+name
keys=['CardGallaryBook.bytes','CardGallaryGroup.bytes']+['i18n/'+p.name for p in (root/'client/Assets/Res/Config/ProtoGen/i18n').glob('*.bytes')]
manifest=root/'client/Assets/Res/Config/ProtoGen/AllTableDataMd5.txt'
before=git('show','HEAD:client/Assets/Res/Config/ProtoGen/AllTableDataMd5.txt')
current=manifest.read_bytes().splitlines()
def key(line):return line.split(b':',1)[0].strip().decode().replace('\\','/')
replacements={key(line):line for line in current if key(line) in keys}
assert len(replacements)==len(keys)
ending=b'\r\n' if b'\r\n' in before else b'\n'
manifest.write_bytes(ending.join(replacements.get(key(line),line) for line in before.splitlines())+ending)
paths=subprocess.check_output(['git','-C',str(src),'diff','--name-only','c9f29fb577bb39ccaa5570e15187ce86cdddbcb5','HEAD']).decode().splitlines()
missing=[p for p in paths if not (root/p).exists()]
assert not missing,missing
subprocess.run(['git','-C',str(root),'add','--sparse','--',*paths],check=True)
print('Only feature files staged; existing master TSV cells preserved; manifest scoped to two tables + localization.')
print(git('diff','--cached','--stat').decode())
