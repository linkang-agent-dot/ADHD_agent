"""Locate observed source directories and missing registry files for eight games."""
import csv,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
EV=ROOT/'evidence/20261116'
games={'last_war':'LastWar','lastz':'LastZ','dark_war_survival':'DarkWar','last_asylum':'LastAsylum','puzzles_and_survival':'PuzzlesAndSurvival','Top-Force':'TopForce','State_of_Survival':'StateOfSurvival'}
for game,folder in games.items():
    m=json.loads((ROOT/folder/'source_manifest.json').read_text(encoding='utf-8'))
    sources=m['sources']
    sample=sources[:1] if isinstance(sources,list) else dict(list(sources.items())[:1])
    listings=[]
    for p in EV.glob('*.json'):
        if p.name.endswith('.receipt.json') or not (game.lower() in p.stem.lower() and 'table' in p.stem.lower()):continue
        obj=json.loads(p.read_text(encoding='utf-8'))
        if isinstance(obj,dict) and isinstance(obj.get('items'),list):
            rows=obj['items']
            selected=[r for r in rows if not r.get('dir') and re.search('skin|dress|surface|march|exterior|appearance|model|base|type',r.get('name',''),re.I)]
            if selected:listings.append({'file':str(p),'url':obj.get('url'),'files':[r['name'] for r in selected]})
    print(json.dumps({'game':game,'version':m.get('version'),'source_sample':sample,'listings':listings},ensure_ascii=False))
