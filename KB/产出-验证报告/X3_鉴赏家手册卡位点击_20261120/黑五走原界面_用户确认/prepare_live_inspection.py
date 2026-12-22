import json
from pathlib import Path
ROOT=Path(__file__).parent
p=ROOT/'inspection.json';d=json.loads(p.read_text(encoding='utf-8'))
files=['UI/Player/UIPlayerInfo.cs','UI/CardBook/UICardBookEntrance.cs','UI/CardBook/CardGroupItem.cs','UI/CardBook/UICardBook.cs']
for rel in files:
    target='C:/x3-project/client/Assets/Scripts/'+rel
    if target not in d['targets']:d['targets'].append(target)
d['references'].append('D:/SeaOriginalRuntime_20261120_1524/baseline.json');p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
print('inspection covers authorized four main-source temporary deltas')
