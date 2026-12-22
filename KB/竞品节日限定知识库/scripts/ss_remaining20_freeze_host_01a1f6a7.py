"""Freeze newly compiled remaining20 source/Sorting host, distinct from approved20 R1/R2."""
from pathlib import Path
script=Path(__file__).with_name('ss_night20_freeze_host_01a1f6a7.py');s=script.read_text(encoding='utf-8-sig')
s=s.replace('UnityProjectVisibilityR1','UnityProjectRemainingR3').replace('冻结宿主_VisibilityR1','冻结宿主_RemainingR3').replace('VisibilityR1_restricted_original_prefab_preview','RemainingR3_original_null_reference_Visibility_Sorting').replace("semantic['supported']","semantic['scope']").replace('com.tap4fun.ssvisibility01a1f6a7','com.tap4fun.ssremainingr301a1f6a7').replace('build_ss_visibility_r1.ps1','build_ss_remaining_r3.ps1').replace('宿主冻结回执.json','余20宿主冻结回执_R3.json')
exec(compile(s,str(script),'exec'))
