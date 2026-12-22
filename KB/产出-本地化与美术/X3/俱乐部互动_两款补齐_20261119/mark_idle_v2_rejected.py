import json
from pathlib import Path
R=Path(__file__).parent;p=R/'source_review_map.json';j=json.loads(p.read_text(encoding='utf-8')) if p.exists() else {};j['20261119-164200-3340']={'skin':'101705','action':'idle','revision':'v2','verdict':'rejected','evidence':'batch/101705/idle/v2/idle_v2_eyes_0.125s.png','reason':'0.875~1.375秒及3.0~3.5秒均闭眼，超过一次正常眨眼<=0.3秒要求；中段嘴略张，未进后处理','next':'v3沿静默动态卡已过方法，只动发梢/衣料，脸部眼嘴固定'};p.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8');print('idle v2 rejected before any processing')
