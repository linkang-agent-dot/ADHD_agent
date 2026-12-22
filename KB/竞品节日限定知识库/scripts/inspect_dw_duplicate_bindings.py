"""Inspect the four flagged Dark War cards without dumping the complete asset index."""
import json
from pathlib import Path
root=Path(__file__).resolve().parent.parent
data=json.loads((root/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))
for r in data['records']:
    if r.get('project')=='dark_war_survival' and r['name'] in ['复仇和正义执行者','复仇','正义执行者','沙虫-Ⅰ','默认外观']:
        print(json.dumps({k:r.get(k) for k in ['key','name','kind','resource_keys','preview_image','model_assets','source']},ensure_ascii=False)[:9000])
