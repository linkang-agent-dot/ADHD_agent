from pathlib import Path
import json,sys,time
from prestige_runtime_20261120 import ROOT
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools');import x3_game_rec as rec
assert not (ROOT/'recording-stopped.json').exists()
result=rec.stop();assert 'rec stopped' in str(result),result
(ROOT/'recording-stopped.json').write_text(json.dumps({'stopped_wall':time.time(),'result':str(result)},indent=2),encoding='utf-8')
print(result)
