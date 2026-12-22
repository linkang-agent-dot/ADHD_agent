"""Run the existing native visibility audit, changing only its isolated output root."""
from pathlib import Path
source=Path(__file__).with_name('dw_single_rig_visible_parts_20261119.py').read_text(encoding='utf-8')
needle='from collect_eight_game_assets import get\n'
assert source.count(needle)==1
source=source.replace(needle,needle+"OUT=OUT/'four_transform'\n")
source=source.replace("inventory=read_json(OUT/'inventory.json')", "inventory=read_json(OUT.parent/'inventory.json')")
source=source.replace("OUT/'source'/Path(bundle).name]", "OUT.parent/'source'/Path(bundle).name,OUT/'source'/Path(bundle).name]")
exec(compile(source,str(Path(__file__)),'exec'),{'__name__':'__main__','__file__':__file__})
