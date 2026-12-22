import json
from pathlib import Path
root = Path(__file__).parents[1]
p = root / 'inspection.json'
d = json.loads(p.read_text(encoding='utf-8'))
source = 'C:/x3-project/client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs'
if source not in d['targets']:
    d['targets'].append(source)
p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding='utf-8')
print('inspection now covers temporary main-repository exact overlay')
