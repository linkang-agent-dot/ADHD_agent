"""Record the latest user-forwarded storage policy and actual free space; never move or delete media."""
import json,shutil
from pathlib import Path
from datetime import datetime
D=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/LW角色发黑_01a1f6a7/冲刺_1356'
policy={'at':datetime.now().astimezone().isoformat(),
        'authority':'Latest received user-forwarded leader14:25 emergency: no new E writes; all new outputs on D; deletion/move requires leader approval',
        'no_new_writes_to_E':True,
        'new_large_outputs_drive':'D', 'new_large_outputs_root':'D:/CompetitorRender/LWLight_01a1f6a7_20261120',
        'minimum_D_free_bytes':5*2**30,'report_any_drive_below_bytes':5*2**30,
        'drive_free_GiB':{x:round(shutil.disk_usage(x+':/').free/2**30,3) for x in ['C','D','E']},
        'existing_E_artifacts_relocated':False,'files_deleted':False,
        'rule':'No new files on E. All new outputs use D and budget to retain at least5GiB. Check C/D/E before new work; report any below5GiB. Inventory E read-only; no deletion or relocation before leader approval.'}
policy['below_5GiB']=[x for x,n in policy['drive_free_GiB'].items() if n<5]
p=D/'磁盘规则_最新.json';p.write_text(json.dumps(policy,ensure_ascii=False,indent=2),encoding='utf-8')
s=D/'状态.json';state=json.loads(s.read_text(encoding='utf-8-sig'));state['storage_policy_latest']={'path':str(p),'new_large_outputs_drive':'D','report_threshold_GiB':5,'at':policy['at']};s.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(policy,ensure_ascii=False))
