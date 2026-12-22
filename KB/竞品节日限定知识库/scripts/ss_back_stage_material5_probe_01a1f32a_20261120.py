"""Bounded five-PNG diagnostic only while the shared Mac has little free storage."""
import json,shutil,os
from pathlib import Path
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');src=E/'原生输入/ss_back_material5_r4';out=E/'原生输入/ss_back_material5_r4_probe';assert not out.exists();shutil.copytree(src,out,copy_function=os.link);read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
# Replace linked metadata via a fresh file, never mutate original input bytes.
for name in ['batch.json','input.json']:
 d=read(src/name)
 if name=='batch.json':d.update(diagnostic_only=True,purpose='five_original_diagnostic_PNG_only_not_full_period_delivery')
 else:d.update(revision=out.name,purpose='five_original_diagnostic_PNG_only_not_full_period_delivery',new_qualification_count=0)
 temp=out/(name+'.new');temp.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8');os.replace(temp,out/name)
print(out)
