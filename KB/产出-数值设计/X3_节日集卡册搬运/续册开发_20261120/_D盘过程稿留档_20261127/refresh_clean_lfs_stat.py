from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,re,subprocess
root=Path(__file__).parent;w=Path(r'D:\X3Worktrees\cardbook-prestige-master-20261120')
status=subprocess.check_output(['git','-C',str(w),'status','--porcelain=v1','-z','--untracked-files=no']).decode().split('\0')
names=[]
for row in status:
    if not row:continue
    assert row[:3]==' M ' and row[3:].startswith('client/Assets/Res/Config/ProtoGen/') and row.endswith('.bytes'),row
    names.append(row[3:])
refs=''.join('HEAD:'+n+'\n' for n in names).encode()
raw=subprocess.check_output(['git','-C',str(w),'cat-file','--batch'],input=refs)
offset=0;expected={}
for name in names:
    end=raw.index(b'\n',offset);header=raw[offset:end].split();assert header[1]==b'blob';size=int(header[2])
    payload=raw[end+1:end+1+size];offset=end+size+2
    m=re.search(rb'oid sha256:([a-f0-9]{64})',payload);assert m,name
    expected[name]=m[1].decode()
with ThreadPoolExecutor(max_workers=8) as pool:
    actual=dict(pool.map(lambda n:(n,hashlib.sha256((w/n).read_bytes()).hexdigest()),names))
bad=[n for n in names if expected[n]!=actual[n]]
receipt={'materialized_stat_dirty_files':len(names),'byte_content_different_from_HEAD_LFS_objects':bad,'all_exact':not bad}
(root/'master-lfs-stat-audit.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
assert not bad,bad[:10]
p=subprocess.run(['git','-C',str(w),'update-index','--refresh','--',*names],capture_output=True)
receipt.update(refresh_exit=p.returncode,refresh_output=p.stdout.decode('utf-8','replace')[:500],status_after=subprocess.check_output(['git','-C',str(w),'status','--porcelain=v1','--untracked-files=no']).decode())
(root/'master-lfs-stat-audit.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
print(json.dumps(receipt))
