from pathlib import Path
import os,sys,json
R=Path(__file__).resolve().parents[1];O=R/'MR5230解冲突_20261109';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');os.chdir(W);sys.path.insert(0,str(W/'gdconfig/scripts'));import pre_push_check
issues=pre_push_check.check_i18n('',base_ref=None);(O/'推送时全量i18n软警告.json').write_text(json.dumps(issues,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(issues,ensure_ascii=False),flush=True)
