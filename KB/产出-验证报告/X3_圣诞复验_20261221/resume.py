from overlay import *
m=json.loads((bak/'manifest.json').read_text())
for p,(i,sha) in m.items():
 f=Path(p)
 if f.exists() and h(f.read_bytes())==sha:continue
 assert i is not None and f.read_bytes()==(bak/i).read_bytes(),p
 if f.name!='AllTableDataMd5.txt':
  b=(shop/'gdconfig/temp_dev/ProtoGen'/f.relative_to(gs if f.is_relative_to(gs) else cl)).read_bytes()
 else:
  rows=f.read_bytes().splitlines(keepends=True)
  for j,l in enumerate(rows):
   k=f.parent/l.split(b' : ')[0].decode()
   if str(k) in m:rows[j]=l.replace(l.split(b' : ')[1].strip(),hashlib.md5(k.read_bytes()).hexdigest().encode())
  b=b''.join(rows)
 assert h(b)==sha,p
 f.write_bytes(b)
print('verified',all(h(Path(p).read_bytes())==sha for p,(i,sha) in m.items()))
