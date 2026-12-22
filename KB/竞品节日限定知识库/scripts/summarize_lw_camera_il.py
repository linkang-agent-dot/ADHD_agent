"""Only print original camera rotation setup and constructor constants, not the whole CIL."""
import json
from pathlib import Path
p=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119\night\WorldCamera_original_il.json')
d=json.loads(p.read_text(encoding='utf-8'));rows=[]
for method in d['methods']:
    instructions=method['instructions']
    for i,ins in enumerate(instructions):
        value=str(ins.get('operand',''))
        if any(k in value for k in ['set_eulerAngles','set_localEulerAngles','Quaternion::Euler','set_rotation','set_localRotation']):
            rows.append({'method':method['method'],'instructions':instructions[max(0,i-10):i+3]})
    if method['method'] in ['.ctor','Init','Awake']:rows.append(method)
out=p.with_name('WorldCamera_rotation_excerpt.json');out.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(rows,ensure_ascii=False))
