"""Exact verified source staging recipe, separate second10 input namespace."""
from pathlib import Path
import sys
p=Path(__file__).with_name('lw_light_stage_samples_01a1f6a7.py');s=p.read_text(encoding='utf-8-sig')
s=s.replace("ids=['16166','16216','16054']","ids=read(R/'美术资产/交付暂存/A主城_20261119/LW角色发黑_01a1f6a7/冲刺_1356/下一20_离线兼容计划.json')['selected_ids']").replace("base=E/'native_inputs'","base=E/'冲刺准备_第二10/native_inputs'").replace("E/'sample_stage.json'","E/'冲刺准备_第二10/sample_stage.json'").replace("assert shutil.disk_usage('D:/').free>=5*2**30","assert shutil.disk_usage(E).free>read(R/'美术资产/交付暂存/A主城_20261119/LW角色发黑_01a1f6a7/冲刺_1356/第二10_源空间估算.json')['upper_estimated_new_source_bytes']+512*2**20")
exec(compile(s,str(p),'exec'))
