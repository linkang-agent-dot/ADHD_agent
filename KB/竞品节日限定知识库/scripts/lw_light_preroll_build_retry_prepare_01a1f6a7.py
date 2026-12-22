"""Preserve failed first-D-build receipts; fix private build guard and retry to a new output directory."""
from pathlib import Path
import shutil,json
D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120');p=D/'UnityProjectOriginalPreroll';out=p/'outputs_r2';assert not out.exists();out.mkdir()
shutil.copyfile(p/'outputs/source_preparation.json',out/'source_preparation.json');(out/'android-prepared.json').write_text('{}',encoding='utf-8')
text=(D/'build_original_preroll.ps1').read_text(encoding='utf-8-sig');assert text.count("Join-Path $previewProject 'outputs'")==1
(D/'build_original_preroll_r2.ps1').write_text(text.replace("Join-Path $previewProject 'outputs'","Join-Path $previewProject 'outputs_r2'"),encoding='utf-8-sig')
print(json.dumps({'previous_failure_preserved':str(p/'outputs'),'retry_outputs':str(out)}))
