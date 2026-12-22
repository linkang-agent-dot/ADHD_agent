"""Print a compact original prefab layout ledger for a research report."""
import json
from pathlib import Path

p = Path(r'D:\gamelab_cache\ui_review_20261117\asylum_prefab_nodes.json')
data = json.loads(p.read_text(encoding='utf-8'))
for n in data['nodes']:
    if n['path'].count('/') <= 3 or n['name'] in ['m_info', 'm_buttons', 'm_Reward', 'm_btn_buy', 'm_day_list', 'm_text_time']:
        attrs = []
        for c in n['components']:
            f = c['fields']
            a = {k: f[k] for k in ['mWidth', 'mHeight', 'mText', 'mSpriteName', 'mPivot', 'cellWidth', 'cellHeight'] if k in f}
            if a:
                attrs.append(a)
        print(json.dumps({'path': n['path'], 'position': n['transform']['m_LocalPosition'], 'attrs': attrs}, ensure_ascii=False))
