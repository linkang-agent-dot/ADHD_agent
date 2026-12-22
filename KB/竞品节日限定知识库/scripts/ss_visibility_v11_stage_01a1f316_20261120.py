"""Reuse V10's verified immutable staging for the next ten audited roots and V11 host."""
from pathlib import Path
p=Path(__file__).with_name('ss_visibility10_stage_01a1f316_20261120.py');s=p.read_text(encoding='utf-8-sig')
replacements=[('认领_前段Visibility10_1338.json','认领_前段Visibility_N201_1440.json'),('前段Visibility10','前段Visibility_N201_1440'),('outputs/v10','outputs/v11'),('宿主源码/v10_','宿主源码/v11_'),('SsOriginalCapture_v10.apk','SsOriginalCapture_v11.apk'),("[('N101',ids[:5]),('N102',ids[5:])]","[('N201',ids[:5]),('N202',ids[5:])]"),("('ss_visibility10_'+group+'_v10_1350')","('ss_visibility_'+group+'_v11_1450')"),('Unapproved claimed original front157 only. Original speed; 365 samples60s of continuing emitters, no all-phase return claim. Original70s273 retained.','Unapproved claimed original front157 only. Original speed and original finite animation/PS intervals retained; covers are excerpts, no strict all-phase return claim.')]
for old,new in replacements:assert old in s,old;s=s.replace(old,new)
exec(compile(s,str(p),'exec'),{'__file__':str(p),'__name__':'__main__'})
