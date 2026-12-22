from pathlib import Path
import json
root=Path(__file__).resolve().parent
g=json.loads((root/'ground_truth.json').read_text('utf-8'))
# Embedding is byte-stable after HTML parsing; suppress closing tags in dim_iap text.
data=json.dumps(g,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
src=(root/'report.template.html').read_text('utf-8-sig')
js=(root/'report.js').read_text('utf-8-sig')
assert '</script>' not in js.lower()
html=src.replace('@@DATA@@',data).replace('@@JS@@',js)
(root/'X3_D33_Payment_Report.html').write_text(html,encoding='utf-8')
print('HTML',len(html.encode('utf-8')), 'bytes')
