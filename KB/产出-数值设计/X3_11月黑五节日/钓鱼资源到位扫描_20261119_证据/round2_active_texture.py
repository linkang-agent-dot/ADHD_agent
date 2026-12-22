import json
from pathlib import Path
p=Path(__file__).parent;d=json.loads((p/'dependencies_df.json').read_text(encoding='utf-8'))
for e in d['edges']:
 if e['guid'] in ['e72454324e70a0e4cbe3ddeebdb45714','b2cc027539d3bb442b4f9b51fb9dd8f7']:print(e['guid'],e['path'])
