import sys
from pathlib import Path
root=Path(__file__).parent;sys.path.insert(0,str(root));from snapshot import Snapshot
s=Snapshot('df');ps=[p for p in s.tree if p.endswith('DisplayKeyChecker.cs')];print(ps)
for p in ps:
 dest=root/'第二轮_20261119'/'source'/'df'/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(s.get(p))
s.close()
