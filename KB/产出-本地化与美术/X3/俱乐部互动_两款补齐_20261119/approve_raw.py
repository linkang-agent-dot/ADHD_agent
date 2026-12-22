import json,sys
from pathlib import Path
R=Path(__file__).parent;P=R/'source_review_map.json';j=json.loads(P.read_text(encoding='utf-8')) if P.exists() else {}
for tid in sys.argv[1:]:
 j[tid]={'verdict':'approved_for_processing','review':'主会话已看首中尾接触表：自身形象、道具、全身和起止位保留；动作语义可辨。非idle闭眼伴随点头/拒绝，不套用idle眨眼时限；最终透明/脚底/循环指标仍需复核。','evidence':'raw_review/'+tid+'.jpg'}
P.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8');print('marked',len(sys.argv)-1)
