"""One case-specific repair; preserve the historical audit evidence, replace only the wrong main-prefab reference."""
from pathlib import Path
p=Path(__file__).parent/'build_report.py'
s=p.read_text(encoding='utf-8')
old='Activity/Module/21201570.prefab'
assert s.count(old)==1, s.count(old)
s=s.replace(old,'Activity/Module/21201567.prefab')
s=s.replace('固定物品先给一份，再由服务端随机一份','每包包含固定份额，以及服务端随机的一份')
p.write_text(s,encoding='utf-8',newline='')
print('builder source reference repaired')
