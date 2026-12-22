"""Reuse verified media collection for the final five independent native jobs."""
import sys
from pathlib import Path
p=Path(__file__).with_name('ss_night20_collect_recovered_01a1f6a7.py');s=p.read_text(encoding='utf-8');s=s.replace("choices=['9','6']","choices=['5']");old="entry=read(E/('recovery_encode_job.json' if a.label=='9' else 'recovery_encode6_job.json'))";assert s.count(old)==1;s=s.replace(old,"entry=read(E/'tail5_encode_job.json')").replace("dest=D/('候选_回收'+a.label)","dest=D/'候选_尾5'");sys.argv=[str(p),'--label','5'];exec(compile(s,str(p),'exec'))
