"""Offline ASR receipt for existing audio/video; one cached model per batch.
Usage: python asr_files.py OUT.json FILE...
"""
import json
from pathlib import Path
import subprocess
import sys
import numpy as np
from faster_whisper import WhisperModel
sys.stdout.reconfigure(encoding='utf-8')
root=Path.home()/'.cache/huggingface/hub/models--Systran--faster-whisper-small/snapshots'
model=WhisperModel(str(next(root.glob('*/model.bin')).parent),device='cpu',compute_type='int8',cpu_threads=2,local_files_only=True)
rows=[]
for name in sys.argv[2:]:
 p=subprocess.run(['ffmpeg','-v','error','-i',name,'-vn','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True)
 audio=np.frombuffer(p.stdout,np.float32).copy()
 ss,info=model.transcribe(audio,language='zh',beam_size=5,vad_filter=False,word_timestamps=True)
 row={'file':name,'segments':[{'t0':s.start,'t1':s.end,'text':s.text,'words':[{'t0':w.start,'t1':w.end,'text':w.word} for w in (s.words or [])]} for s in ss]}
 rows.append(row);Path(sys.argv[1]).write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
 print(Path(name).name,[(s['t0'],s['t1'],s['text']) for s in row['segments']],flush=True)
