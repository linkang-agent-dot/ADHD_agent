"""Offline only: exact old sources/camera and existing frozen light APK. No native job submission."""
import sys
from pathlib import Path
script=Path(__file__).with_name('lw_light_stage_samples_01a1f6a7.py');s=script.read_text(encoding='utf-8-sig')
old="ids=['16166','16216','16054']";new="ids=read(R/'美术资产/交付暂存/A主城_20261119/LW角色发黑_01a1f6a7/冲刺_1356/下一10_离线兼容计划.json')['selected_ids']";assert s.count(old)==1;s=s.replace(old,new).replace("base=E/'native_inputs'","base=E/'冲刺准备_第一10/native_inputs'").replace("assert shutil.disk_usage('D:/').free>=5*2**30","assert shutil.disk_usage(E).free>2*2**30, 'Need measured E reserve for offline source preparation; latest13:56 does not stop on D low'").replace("E/'sample_stage.json'","E/'冲刺准备_第一10/sample_stage.json'")
exec(compile(s,str(script),'exec'))
