"""Register cover-only postprocessing without resetting existing qualified roots."""
import json
from pathlib import Path
from datetime import datetime
S=Path(__file__).resolve().parent;D=S.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');p=D/'后处理接管_原批own_sixth_cover2_r11.json';assert not p.exists()
p.write_text(json.dumps(dict(at=datetime.now().astimezone().isoformat(),original_batch='own_sixth_cover2_r11',native_job='20261120-105032-da64e0',native_input=str(E/'原生输入/ss_back_sixth_cover2_r11'),ids=['29201135','29201279'],postprocessing_owner='01a1f32a',policy='Two cover updates only. Preserve existing qualified flags and frozen sixth batch full GIF/MP4/PNG SHA; no new qualification.'),ensure_ascii=False,indent=2),encoding='utf-8');print(p)
