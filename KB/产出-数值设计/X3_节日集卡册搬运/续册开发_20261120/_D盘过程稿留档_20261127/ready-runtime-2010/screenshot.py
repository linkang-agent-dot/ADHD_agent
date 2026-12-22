import sys
from pathlib import Path
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools')
import x3_actv_shot
p=Path(__file__).parent/(sys.argv[1]+'.png')
assert not p.exists(),p
assert x3_actv_shot.shot(str(p)),p
print(str(p))
