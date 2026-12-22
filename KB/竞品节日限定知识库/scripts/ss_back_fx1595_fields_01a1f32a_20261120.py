"""Read mixed FX/wrapper root1595 fields with the proven reader, preserve FX7 proof."""
from pathlib import Path
p=Path(__file__).with_name('ss_back_fxquality_fields_01a1f32a_20261120.py');s=p.read_text(encoding='utf-8');old="ids=['29200920','29200921','29201317','29201373','29201456','29201544','29201549']";assert s.count(old)==1;s=s.replace(old,"ids=['29201595']").replace('FXQuality7原字段.json','FXQuality1595原字段.json');exec(compile(s,str(p),'exec'))
