"""Preserve quiet syllables: explicit word/phrase windows from local ASR + waveform.
No new voice generation; source recordings remain unchanged.
"""
import json
from pathlib import Path
import subprocess
import sys
sys.stdout.reconfigure(encoding='utf-8')
src=Path(r'C:\ADHD_agent\KB\产出-本地化与美术\X3\钓鱼_阿米娜钓鱼大师_20261106\落地进游戏_20261110\第2层剧本R6\配音')
out=Path(r'D:\KB_录屏过程稿\阿米娜第2层_20261113\romance_codex')
cuts=[('N1_words','N1v3_h',0,1.6),('N1_hm','N1v3_h',2.12,2.916),
      ('P3_first','P3_a',0,1.48),('P3_second','P3_a',2.02,3.297),
      ('P4_first','P4_b',0,.83),('P4_now','P4_b',1.17,1.85),('P4_you','P4_b',2.25,3.553),
      ('P5_first','P5_b',0,1.35),('P5_then','P5_b',1.65,2.55),('P5_close','P5_b',2.96,4.95),
      ('P6_hm','P6_b',0,.95),('P6_stay','P6_b',1.38,3.693)]
for name,s,t0,t1 in cuts:
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(src/(s+'.wav')),'-ss',str(t0),'-to',str(t1),'-ac','2','-ar','48000',str(out/(name+'.wav'))],check=True)
(out/'voice_cut_receipt.json').write_text(json.dumps(cuts,ensure_ascii=False,indent=2),encoding='utf-8')
print('prepared',len(cuts),'voice phrases; no new generation')
