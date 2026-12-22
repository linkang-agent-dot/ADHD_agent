"""Allow the actual final partial batch, rather than inventing IDs or waiting for ten."""
from pathlib import Path
R=Path(__file__).resolve().parent
p=R/'lw_light_sprint_prepare_batch_01a1f6a7.py';s=p.read_text(encoding='utf-8-sig');old="['第三10','第四10','第五10','第六10','第七10']";assert s.count(old)==1;s=s.replace(old,"['第三10','第四10','第五10','第六10','第七10','尾9']");anchor='s=s[:s.index(anchor)]+"\\nprint';assert s.count(anchor)==1;s=s.replace(anchor,"s=s.replace('assert len(selected)==10','assert 1<=len(selected)<=10');"+anchor);compile(s,str(p),'exec');p.write_text(s,encoding='utf-8')
p=R/'lw_light_sprint_review10_01a1f6a7.py';s=p.read_text(encoding='utf-8-sig');assert s.count("'count':10")==1;s=s.replace("'count':10","'count':len(records)");compile(s,str(p),'exec');p.write_text(s,encoding='utf-8');print('ACTUAL_TAIL_COUNT_SUPPORTED')
