import json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
path=ROOT/'State_of_Survival/corpus_en_zh.jsonl'
album=[];strong=[]
for n,line in enumerate(path.open(encoding='utf-8'),1):
    r=json.loads(line); s=' '.join(str(v) for v in r.values())
    if re.search(r'album|sticker|卡册|集卡|收藏册|图鉴',s,re.I):
        album.append({'line':n,**r})
        if re.search(r'reset|round|again|complet|重置|轮|再次|集齐|收集满',s,re.I):strong.append({'line':n,**r})
(ROOT/'State_of_Survival/album_hits.json').write_text(json.dumps(album,ensure_ascii=False,indent=2),encoding='utf-8')
print('SS album hits',len(album),'strong',len(strong))
for r in strong: print(json.dumps(r,ensure_ascii=False))
