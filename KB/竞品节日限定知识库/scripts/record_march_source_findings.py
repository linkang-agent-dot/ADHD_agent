"""Persist bounded source conclusions for handoff; no web or device mutation."""
import csv,hashlib,json
from pathlib import Path
from datetime import datetime
ROOT=Path(__file__).resolve().parent.parent;CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
with (CACHE/'dark_war_survival/tables/decoration.csv').open(encoding='utf-8-sig',newline='') as f:dw={r['id']:r for r in csv.DictReader(f)}
fields=['model','model_world','icon','image','model_effect','model_move_effect','idle_ani','animation','spine','pd_speed']
groups=[]
for ids in [('40002','40016'),('40000','49900')]:
    rows=[dw[i] for i in ids]
    groups.append({'ids':ids,'same_fields':[k for k in fields if rows[0][k]==rows[1][k]],'different_fields':{k:{ids[0]:rows[0][k],ids[1]:rows[1][k]} for k in fields if rows[0][k]!=rows[1][k]},'source_rows':rows,'conclusion':'共享model_world引用已证；同图不等于绑定错，也不据单个world根断言最终完整外观相同。图库当前按同图合并，别名留在详情。'})
path=ROOT/'美术资产/DW_两组行军重图配置核查_20261119.json'
path.write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'source':str(CACHE/'dark_war_survival/tables/decoration.csv'),'source_sha256':hashlib.sha256((CACHE/'dark_war_survival/tables/decoration.csv').read_bytes()).hexdigest(),'groups':groups},ensure_ascii=False,indent=2),encoding='utf-8')
status_path=ROOT/'美术资产/动态外显_分工进度.json';raw=status_path.read_text(encoding='utf-8');status=json.loads(raw)
status.update(updated_at=datetime.now().astimezone().isoformat(),lastz_dynamic_status='blocked_loading_after_900s_owned_install_cleaned_device_released',lastz_cleanup_job='20261119-043104-6e92ca',darkwar_dynamic_job='20261119-042247-b92204',darkwar_dynamic_status='blocked_old_version_after_cancel_600s_owned_install_cleaned_device_released',darkwar_cleanup_job='20261119-043554-b45719',pns_default_sequence_status='8_frames_0.8s_original_shadow_attached_web_verification_pending',pns_default_sequence_proof=str(ROOT/'美术资产/P&S_初始行军原序列还原_20261119.json'))
assert status_path.read_text(encoding='utf-8')==raw
status_path.write_text(json.dumps(status,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'dw_groups':len(groups),'path':str(path),'devices':'our S21/Fold registrations released; other jobs untouched','pns_status':status['pns_default_sequence_status']},ensure_ascii=False))
