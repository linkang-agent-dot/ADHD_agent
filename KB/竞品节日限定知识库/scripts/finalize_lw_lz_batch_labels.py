import json
from pathlib import Path
P=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\native_appearance_overlays.json');raw=P.read_bytes();d=json.loads(raw)
d['last_war-skin-10010']['approved_cover_excerpt']={'approved':True,'authority':'leader2200 revised LW10 approval','wholecycle':False,'complete_original_cycle_approved':False,'speed_multiplier':1.0,'duration_seconds':6,'source_kind':'original_resource_particle_excerpt','label':'节选，完整周期见详情','full_emitter_interval_detail_seconds':10}
d['last_war-skin-17001'].update(default_acquisition=True,acquisition_classification={'class':'default','counts_as_nondefault_appearance':False,'authority':'leader1956','evidence':'原名称默认皮肤-雪地、原is_default=true；非默认新增不计'})
assert P.read_bytes()==raw
stage=P.with_suffix('.json.next');stage.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8');stage.replace(P)
print('Pumpkin excerpt explicit; snow17001 default separate')
