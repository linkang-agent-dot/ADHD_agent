from snapshot import Snapshot,ROOT
import json
s=Snapshot('df');names=[p[len('gdconfig/tsv/'):-4] for p in s.tree if p.startswith('gdconfig/tsv/ActvPuzzle') and p.endswith('.tsv')];print('PUZZLE',names)
for n in names:
 rs=s.table(n);chosen=[{k:v for k,v in r.items() if v and not k.startswith('列')} for r in rs if any(r.get(k) in {'1117','117'} for k in ['Group','GroupID','ContentID','_id'])];print(n,chosen[:3])
s.close()
