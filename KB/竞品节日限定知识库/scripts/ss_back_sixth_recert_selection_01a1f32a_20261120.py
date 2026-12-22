"""Select old immutable inputs for recertification only, not batch acceptance."""
import json
from pathlib import Path
D=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';p=D/'第六批_历史源认证准备.json';assert not p.exists();p.write_text(json.dumps({'accepted':[{'id':'29201135','batch':'own_zero1135_tight6'},{'id':'29201279','batch':'own_zero5a_r10'}],'visual_review':'not_a_visual_review','scope':'Input recertification selection only. Final ten-root actual GIF review will be separate; no qualification or leader approval is asserted.'},ensure_ascii=False,indent=2),encoding='utf-8');print(p)
