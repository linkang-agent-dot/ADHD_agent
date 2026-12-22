from pathlib import Path
import shutil
R=Path(__file__).parent;old=R.parent/'legend-weather-fix'
for n in ['source-info.json','verify_boundaries.py','summarize_delivery.py','review_frames.py']:shutil.copyfile(old/n,R/n)
s=(old/'record_clean.py').read_text(encoding='utf-8').replace('/legend-weather-fixed','/master-only');(R/'record_clean.py').write_text(s,encoding='utf-8')
print('Prepared new-version continuous capture and boundary regressions')
