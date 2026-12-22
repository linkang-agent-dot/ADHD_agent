# -*- coding: utf-8 -*-
"""渲染审计：ground_truth 关键值必须原样出现在 HTML；无外部资源；<img> 必须是 data URI。"""
import json,re,sys
from pathlib import Path
H=Path(__file__).resolve().parent
g=json.loads((H/'ground_truth.json').read_text(encoding='utf-8'))
h=(H/'黑五钓鱼整期回归_D1-D5_FINAL.html').read_text(encoding='utf-8')
P=g['period']
must=[f"${P['rev']:,.0f}",f"{P['payrate']*100:.1f}%",f"${P['arpu']:,.2f}",f"${P['arppu']:,.2f}",f"{P['buyers']:,}",f"{P['all_payers']:,}",
 f"{float(g['roi']['d5']['all']['core_roi']):.2f}×",f"{float(g['roi']['d5']['top20']['core_roi']):.2f}×",f"{g['rank_overall']['ge10000']}",
 f"${g['extrapolation']['proj7']:,.0f}"]
for d in g['daily']: must+= [f"${d['rev']:,.2f}",f"{d['buyers']:,}",f"{d['payrate']*100:.1f}%"]
for f in g['family']: must.append(f"${f['rev']:,.2f}")
for c in g['compare']: must+= [f"${c['rev']:,.2f}",f"{c['payrate']*100:.1f}%"]
miss=[m for m in must if m not in h]
ext=re.findall(r'(?:src|href)=["\'](https?:|//)[^"\']*',h)
imgs=[s for s in re.findall(r'<img[^>]+src=["\']([^"\']+)',h) if not s.startswith('data:')]
print('checked',len(must),'missing',miss,'external',ext,'non-data img',imgs)
sys.exit(1 if miss or ext or imgs else 0)
