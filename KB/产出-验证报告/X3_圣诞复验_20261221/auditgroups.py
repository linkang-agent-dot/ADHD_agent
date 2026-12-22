from cl import *
a,b=[set(Path(t+'.txt').read_text().splitlines()) for t in ['787c4e6510e','79c705479b8']]
df='f8c7e15eca8'
d=collections.defaultdict(list)
for block in git('log','--no-merges','--format=@@%h %s','--name-only',base+'..'+df,'--','client').decode().split('@@')[1:]:
 lines=block.strip().splitlines()
 for p in lines[1:]:
  if p in a and not p.endswith(('.meta','.bytes','.asset','.txt')) and 'cannon' not in p.lower() and '/CSShared' not in p:
   d[lines[0][:47]].append(p)
for k,ps in d.items(): print(len(ps),k)
