"""Locate exact original world sticker atlas keys in the existing exported asset index."""
import csv,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
source=CACHE/'last_war/art_index/art_index.csv'
with source.open(encoding='utf-8-sig',newline='') as f:
    reader=csv.DictReader(f);columns=reader.fieldnames
    matches=[r for r in reader if any('mapsticker_default' in v.lower() or 'mapsticker_s3' in v.lower() for v in r.values())]
p=ROOT/'美术资产/LastWar_行军表情_原图集候选_20261119.json';p.write_text(json.dumps({'source':str(source),'columns':columns,'matches':matches,'status':'source_candidates_no_render_accepted'},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'columns':columns,'matches':matches,'out':str(p)},ensure_ascii=False)[:5000])
