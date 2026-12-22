"""Freeze compiled generic zero-size gate and exact successful three-instance source contract."""
from pathlib import Path
p=Path(__file__).with_name('ss_night20_freeze_host_01a1f6a7.py');s=p.read_text(encoding='utf-8')
for old,new in [('UnityProjectVisibilityR1','UnityProjectVisibilityR2'),('冻结宿主_VisibilityR1','冻结宿主_VisibilityR2'),('VisibilityR1_restricted_original_prefab_preview','VisibilityR2_restricted_original_prefab_zero_geometry_validation'),('com.tap4fun.ssvisibility01a1f6a7','com.tap4fun.ssvisibilityr201a1f6a7'),('build_ss_visibility_r1.ps1','build_ss_visibility_r2.ps1'),('宿主冻结回执.json','宿主冻结回执_R2.json')]:assert old in s;s=s.replace(old,new)
anchor="copy(P/'outputs/SsOriginalCapture.apk','SsOriginalCapture.apk');";assert s.count(anchor)==1
extra="""copy(E/'来源证据/29200687_全部原空槽核验.json','native-verified/source_all_null_slots.json')
copy(E/'原生输入/ss_one_29200687_full2/input.json','native-verified/input.json')
copy(E/'原生输入/ss_one_29200687_full2/requests/29200687-cycle.json','native-verified/capture_request.json')
copy(E/'单根原生作业/20261120-052313-db95b3/out/29200687/cycle/probe.json','native-verified/probe.json')
copy(E/'单根原生作业/20261120-052313-db95b3/verify.json','native-verified/input_verify.json')
"""
s=s.replace(anchor,extra+anchor);exec(compile(s,str(p),'exec'))
