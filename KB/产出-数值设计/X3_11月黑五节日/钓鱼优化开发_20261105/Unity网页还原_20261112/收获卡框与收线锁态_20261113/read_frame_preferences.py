import json
from pathlib import Path
p=Path('C:/Users/linkang/.agents/skills/x3-media/config.json');d=json.loads(p.read_text(encoding='utf-8'))
print(json.dumps({k:v for k,v in d.items() if any(w in k.lower() for w in ['model','style','prefer'])},ensure_ascii=False))
p=Path('C:/x3-project/gdconfig/tsv/i18n/Text__Text.tsv')
lines=p.read_text(encoding='utf-8-sig').splitlines()
for line in lines:
 cols=line.split('\t')
 if any(x=='图鉴收集奖励' for x in cols):print(json.dumps(cols[:4],ensure_ascii=False))
