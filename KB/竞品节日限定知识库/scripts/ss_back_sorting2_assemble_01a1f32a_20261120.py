"""Zero-download assembly of exact pure sorting roots from existing original source cache."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_script8_assemble_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8')
old="plan=read(O/'取源计划.json');assert len(plan['selected_roots'])==8;assert read(J/'source_verify.json')['matches'] and read(J/'job_status.json')['state']=='passed';receipt=read(J/'out/download_manifest.json');assert receipt['complete'] and receipt['accepted']==len(plan['downloads'])"
new="plan=read(O/'取源计划.json');assert len(plan['selected_roots'])==2 and plan['pending_count']==0 and not plan['downloads'];receipt={'receipts':[]} # No download job fabricated: all physical originals reused from plan locators."
changes={"O=E/'脚本8'":"O=E/'排序2'",old:new,"str(J/'source_verify.json')":"str(O/'取源计划.json')","in ({'ParticleVisualEffect'},{'SimpleVisualEffect'})":"== {'RendererSortingLayerModifier'}","原脚本闭包_仅ParticleSimple.json":"原脚本闭包_仅SortingLayer.json"}
for old,new in changes.items():
 assert s.count(old)>=1,(old,s.count(old));s=s.replace(old,new)
exec(compile(s,str(p),'exec'))
