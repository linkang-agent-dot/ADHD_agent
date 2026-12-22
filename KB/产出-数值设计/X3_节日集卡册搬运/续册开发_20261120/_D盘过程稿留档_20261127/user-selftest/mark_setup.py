from datetime import datetime
import json
from prestige_runtime_20261120 import ROOT,OWNER,SESSION
p=json.loads(OWNER.read_text(encoding='utf-8-sig'));assert p['current_owner']==SESSION
assert (ROOT/'overlay-applied.json').is_file()
p.update(at=datetime.now().isoformat(),state='cardbook_user_selftest_preparing',live_written=True,recording=False,evidence=str(ROOT),backup=str(ROOT/'original'),reason='17:32用户自测，恢复17:04的23文件及私有开关1；不进入Play、不登录，用户允许前不还原')
OWNER.write_text(json.dumps(p,ensure_ascii=False,indent=2),encoding='utf-8')
print('Selftest preparation recorded; live overlay retained pending user approval to restore')
