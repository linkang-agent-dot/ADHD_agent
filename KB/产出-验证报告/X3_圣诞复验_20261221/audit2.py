from cl import *
df='f8c7e15eca8'
refs=['787c4e6510e','79c705479b8']
scope=set(Path('scope.txt').read_text().splitlines())
def delta(a,b):return set(git('diff','--name-only','--no-renames',a,b).decode().splitlines())
allp=set()
for t in refs:
 mb=git('merge-base',t,df).decode().strip()
 need=delta(mb,df)&delta(t,df)
 print(t,mb[:11],len(need),collections.Counter(p.split('/')[0] for p in need))
 Path(t+'.txt').write_text('\n'.join(sorted(need)))
 allp.update(need)
rest=[p for p in sorted(allp-scope) if p.startswith('client/') and 'cannon' not in p.lower() and not p.endswith(('.meta','.bytes'))]
print(collections.Counter('/'.join(p.split('/')[2:4]) for p in rest))
print(' '.join(p.split('/')[-1] for p in rest if p.endswith(('.cs','.asset','.txt','.proto'))))
print('server', ' '.join(p.split('/')[-1] for p in sorted(allp) if p.startswith('server/') and p.endswith('.cs') and 'cannon' not in p.lower()))
