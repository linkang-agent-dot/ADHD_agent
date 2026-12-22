import json
from pathlib import Path
p=Path(r'D:\gamelab_cache\la_device_presentation_20261117\viewer_results\20261117-141927-459fdb\out\20261117-141927-459fdb')
for name in ['session-report.json','final-completion.json','final-probe.json']:
 d=json.loads((p/name).read_text(encoding='utf-8-sig'));print(name,'keys',list(d));print(json.dumps({k:(len(v) if isinstance(v,list) else v) for k,v in d.items() if k not in ['apk_files','runs']},ensure_ascii=False)[:6500])
