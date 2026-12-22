from cl import *
import re
d=collections.defaultdict(list)
for block in git('log','--no-merges','--format=@@%h %s','--name-only',base+'..'+df,'--','client').decode().split('@@')[1:]:
 lines=block.strip().splitlines()
 for p in lines[1:]:
  if p:d[p].append(lines[0][:11])
diffset=diff(base,df)
for p in sorted(d):
 if p in diffset and 'Cannon' not in p and (p.endswith('.cs') or 'DisplayKey' in p or p.endswith('.txt') or p.endswith('.asset') and 'Config' not in p):print(p.split('/')[-1],','.join(d[p][:5]))
