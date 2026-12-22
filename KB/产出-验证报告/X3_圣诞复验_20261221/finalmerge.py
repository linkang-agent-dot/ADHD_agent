exec(open('compare.py').read())
assert len(changes)==21
files=git('diff','--name-only','--diff-filter=U').decode().splitlines()
def read(ref,p):return git('show',ref+':'+p).decode().replace('\r\n','\n')
def parse(s,display):
 sep='  - key: ' if display else '    - key: '
 head,*items=s.split(sep)
 m={i.splitlines()[0]:i for i in items}
 assert len(items)==len(m)
 return head,m
for p in files:
 if p.startswith(proto):
  assert str(Path(p[len(proto):])) in changes
  (w/p).write_bytes((out/p[len(proto):]).read_bytes())
  continue
 assert p.endswith('.asset')
 display='Display_' in p
 base,ours,theirs=[parse(read(':'+str(i),p),display) for i in [1,2,3]]
 h,v=ours
 assert all(x[1].get(k)==b for k,b in base[1].items() for x in (ours,theirs)),p
 for k,b in theirs[1].items():
  if k in v:assert v[k]==b
  else:v[k]=b
 if display: s=h+''.join('  - key: '+b for b in v.values())
 else:s=h.split('    keys:')[0]+'    keys:\n'+''.join('    - '+k+'\n' for k in v)+'    values:\n'+''.join('    - key: '+b for b in v.values())
 print(p,len(v))
 (w/p).write_bytes(s.encode())
git('add','--',*files)
assert not git('diff','--name-only','--diff-filter=U')
print('resolved')

