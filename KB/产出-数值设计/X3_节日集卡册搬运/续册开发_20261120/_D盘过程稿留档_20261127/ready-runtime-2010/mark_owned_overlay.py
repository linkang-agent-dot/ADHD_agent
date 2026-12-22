import json
from datetime import datetime
from prestige_runtime_20261120 import ROOT,OWNER,SESSION
p=json.loads(OWNER.read_text(encoding='utf-8-sig'));assert p['current_owner']==SESSION
assert (ROOT/'overlay-applied.json').is_file()
p.update(at=datetime.now().isoformat(),state='cardbook_merged_runtime_overlay',live_written=True,recording=False,evidence=str(ROOT),backup=str(ROOT/'original'),reason='16:17合流后短流程补验；25文件最小叠加，正式开关0')
OWNER.write_text(json.dumps(p,ensure_ascii=False,indent=2),encoding='utf-8')
print('Owned overlay state recorded')
