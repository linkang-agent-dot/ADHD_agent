"""Print only automatic lifecycle ARM64 bodies, avoiding unbounded game-event output."""
import json
from pathlib import Path
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120')
text=(E/'原脚本证据/世界事件_原ARM64.txt').read_text(encoding='utf-8')
for block in text.split('\n{"offset"'):
 if not block.startswith(':'):continue
 block='{"offset"'+block;header=block.splitlines()[0];m=json.loads(header)
 if m['type']=='GameEventReceiver' and any(k in m['signature'] for k in ('Awake(','LateUpdate(','CreateGameAnimator(','GameEventReceiver()')):print(block)
