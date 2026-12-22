"""Read-only reproduction of the push i18n warnings, without notifications."""
from pathlib import Path
import sys,json,os
w=Path(r'D:\X3Worktrees\cardbook-prestige-20261120')
os.chdir(w/'gdconfig');sys.path.insert(0,str(w/'gdconfig/scripts'))
import pre_push_check
issues=pre_push_check.check_i18n('',base_ref=None)
out=Path(__file__).parent/'续册开发_20261120/定案_1345'
(out/'push_i18n告警.json').write_text(json.dumps(issues,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(issues,ensure_ascii=False,indent=2))
