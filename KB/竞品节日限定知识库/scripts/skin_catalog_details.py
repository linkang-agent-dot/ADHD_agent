"""Summarize classification/source identities for the eight confirmed games."""
import csv
import json
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(r'D:\gamelab_cache')
for game,name,col in [('State_of_Survival','dress_up_main','Type'),('last_asylum','mapskininfo','type'),('puzzles_and_survival','castlesurfaceconfig','itemChildType')]:
    path=CACHE/game/'probe_20261116/tables'/(name+'.csv')
    with path.open(encoding='utf-8-sig',newline='') as f:rs=list(csv.DictReader(f))
    samples={}
    for r in rs:samples.setdefault(r[col],[]).append({k:v for k,v in r.items() if k.lower() in ['id','internalid','type','name','name_zh','model','model_3d','modelworld','mapmodel','pic','icon','uipic','itemchildtype','platgiftname']})
    print(json.dumps({'game':game,'table':name,'counts':dict(Counter(r[col] for r in rs)),'samples':{k:v[:2] for k,v in samples.items()}},ensure_ascii=False))
for folder in ['LastWar','LastZ','DarkWar','LastAsylum','TopForce','PuzzlesAndSurvival']:
    p=ROOT/folder/'source_manifest.json'
    obj=json.loads(p.read_text(encoding='utf-8'))
    print('MANIFEST',folder,type(obj).__name__,list(obj)[:12] if isinstance(obj,dict) else str(obj[:1])[:900])
