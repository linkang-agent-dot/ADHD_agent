"""Check type labels against source text and visible-image roles before publication."""
import csv,json
from pathlib import Path
base=Path(r'D:\gamelab_cache\Top-Force\probe_20261116\tables')
with (base/'SkinConf.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
for row in rows:
    if int(row['ID'])>=2000:
        print(json.dumps({k:v for k,v in row.items() if k in ['ID','Name__CN','Name__EN','Icon','Model','UnlockImage','SkinImage','UnlockType']},ensure_ascii=False))
