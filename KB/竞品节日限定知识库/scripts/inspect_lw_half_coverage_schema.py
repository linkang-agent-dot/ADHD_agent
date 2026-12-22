import json
from pathlib import Path
A=Path(__file__).resolve().parent.parent/'美术资产'
for name in ['LW后半154_总收口_20261120.json','LW后半154_当前封面清单_20261120.json']:
 d=json.loads((A/name).read_text(encoding='utf-8'));print(json.dumps({'file':name,'fields':{k:(f'list[{len(v)}]' if isinstance(v,list) else 'dict' if isinstance(v,dict) else v) for k,v in d.items()}},ensure_ascii=False))
