import json
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent
D=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班'
reason='自验退回：原UNorm8顶点色未经255归一，潜艇气流过曝遮挡主体；r1四款暂不接库，正在r2修复复验'
p=D/'补网格_r1_清单.json';rows=json.loads(p.read_text(encoding='utf-8'))
for row in rows:
 row.update(ready_for_review=False,visual_review=reason)
 (D/row['model']/'补网格_r1_交付.json').write_text(json.dumps(row,ensure_ascii=False,indent=2),encoding='utf-8')
p.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
p=D/'README.md';p.write_text('> **r1自验退回，暂不接库。** '+reason+'\n\n'+p.read_text(encoding='utf-8'),encoding='utf-8')
p=D/'夜班状态.json';s=json.loads(p.read_text(encoding='utf-8'));s.update(checkpoint_at=datetime.now().astimezone().isoformat(),partial_roots=1,owned_active_blender=True,phase='DW r1四款自验发现UNorm8顶点色未归一导致潜艇气流过曝，已退回r1；r2按源format2除255修复重渲。此前火车2网格候选保留。P&S65/80图集GUID已定位，CDN404/AWM不可达。')
p.write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding='utf-8')
p=R.parent.parent/'CodexMemory/MEMORY.md'
assert p.is_file(),p
text=p.read_text(encoding='utf-8');entry='- [DW与P&S夜班19:56重新授权](../KB/竞品节日限定知识库/美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班接管.md)：最新19:56已覆盖此前18:24撤回，01a1f316继续DW原FX余项+P&S65非默认；LastZ原PS/真机停止与网页01a1ef08唯一写者保持。当前原独立网格候选自验修复中，P&S65绑定80原图集GUID但动态包未获取；合格计数不含部分补件。每整点本地report任务仅回报台账，不自动研究。\n'
if entry not in text:p.write_text(text.replace('## 工具与运行时\n','## 工具与运行时\n'+entry,1),encoding='utf-8')
print(reason)
