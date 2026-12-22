"""Fresh final-file decode/spec/hash and actual frame evidence. No source edits.
Usage: python check_final.py FINAL.mp4 CLEAN_META.json OUTDIR
"""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
sys.stdout.reconfigure(encoding='utf-8')
src,mp,out=map(Path,sys.argv[1:4]);out.mkdir(exist_ok=True,parents=True)
def run(args):
 p=subprocess.run([str(x) for x in args],capture_output=True)
 if p.returncode:raise RuntimeError(p.stderr.decode('utf-8','replace'))
 return p.stdout
m=json.loads(mp.read_text(encoding='utf-8'))
probe=json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',src]))
run(['ffmpeg','-v','error','-i',src,'-f','null','-'])
with src.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
frames=[]
def snap(label,t):
 p=out/(label+'.png')
 run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',src,'-frames:v','1',p])
 frames.append({'label':label,'time':t,'path':str(p)})
for i,q in enumerate(m['qte'],1):snap(f'QTE{i}',q['out_t0']+min(3.7,(q['t1']-q['t0']+q.get('_extra',0))*.8))
extras=[(q['t1'],q.get('_extra',0)) for q in m['qte']]
shift=lambda t:t+sum(e for b,e in extras if t>=b-1e-6)
for i,s in enumerate(m['subs'],1):snap(f'sub_{i}',shift((s['t0']+s['t1'])/2))
for i,(_,end) in enumerate(m['part_bounds'][:-1],1):
 t=shift(end)
 snap(f'seam{i}_before',max(0,t-.09));snap(f'seam{i}_after',t+.09)
snap('ending',m['total']-.5)
receipt={'file':str(src),'sha256':sha,'probe':probe,'decode_exit':0,'frames':frames,
         'loudness_LUFS_dBTP':m['loudness_after_LUFS_TP'],'meta':str(mp)}
(out/'final_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
print('final decode 0; duration',m['total'],'sha256',sha,'frames',len(frames))
