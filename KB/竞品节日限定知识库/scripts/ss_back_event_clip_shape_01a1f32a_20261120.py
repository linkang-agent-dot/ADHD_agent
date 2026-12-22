"""Print bounded original clip locator schema for the exact GameEvent closure."""
import json
from pathlib import Path
p=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120/GameEvent4/十根原对象引用闭包.json')
d=json.loads(p.read_text(encoding='utf-8-sig'))
for r in d['records']:
 print(json.dumps(dict(id=r['id'],clips=r['original_clips']),ensure_ascii=False)[:4500])
