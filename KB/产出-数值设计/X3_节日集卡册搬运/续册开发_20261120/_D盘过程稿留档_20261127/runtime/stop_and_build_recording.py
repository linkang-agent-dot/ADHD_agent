import json,sys,time
from pathlib import Path
root=Path(__file__).parent
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools')
import x3_game_rec as rec
r=rec.stop();print(r,flush=True);assert 'rec stopped' in str(r),r
(root/'recording-stopped.json').write_text(json.dumps({'at':time.time(),'result':str(r)}),encoding='utf-8')
print(rec.build(str(root/'continuous-frames'),str(root/'prestige-raw.mp4')),flush=True)
