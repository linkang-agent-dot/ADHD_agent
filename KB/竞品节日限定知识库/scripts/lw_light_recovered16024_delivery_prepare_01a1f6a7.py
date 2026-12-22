"""Prepare a D-only encoding batch using recovered real legacy PNGs and the already captured V28 full-component probe."""
import json,hashlib,shutil
from pathlib import Path
from datetime import datetime
E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120');D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
proof=read(D/'原作业旧PNG恢复_16024/回收验证.json');archive=Path(proof['local_archive']);assert sha(archive)==proof['archive_SHA256'] and proof['source_files_unchanged'] and proof['frame_count']==194
source=E/'冲刺准备_原组件样本1_r2';stage=read(source/'sample_stage.json');jobs=read(source/'jobs.json');assert stage['ids']==['16024']
native=jobs['jobs']['16024'];assert native['released'] and native['native_captured'] and native['matches'] and native['job']=='20261120-095544-447d8f'
target=D/'冲刺准备_原PNG恢复16024';assert not target.exists() and shutil.disk_usage('D:/').free>5*2**30;target.mkdir()
old=stage['records'][0]['old_record'];original=dict(old['original_frames'])
old['original_frames']={'path':str(archive),'sha256':sha(archive),'bytes':archive.stat().st_size,'legacy_archive_missing':original,
                        'recovered_original_PNG_provenance':str(D/'原作业旧PNG恢复_16024/回收验证.json'),
                        'recovered_from_original_job':proof['source_job'],'new_container_not_original_deleted_ZIP':True}
stage.update(at=datetime.now().astimezone().isoformat(),reference_recovery_provenance=str(D/'原作业旧PNG恢复_16024/回收验证.json'),
             original_approved_manifest_unchanged=True,native_capture_reused_no_new_render=True,new_outputs_D_only=True)
(target/'sample_stage.json').write_text(json.dumps(stage,ensure_ascii=False,indent=2),encoding='utf-8')
(target/'jobs.json').write_text(json.dumps(jobs,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'batch':str(target),'id':'16024','old_original_PNG_frames':194,'reused_native_job':native['job'],'source_old_ZIP_not_recreated':True},ensure_ascii=False))
