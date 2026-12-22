import subprocess,os
import numpy as np
from PIL import Image
W='E:/kraken_fix/'; OUT='C:/Users/linkang/AppData/Local/Temp/claude/s/624288333574/scratchpad/kraken_check/fix/'
os.makedirs(OUT,exist_ok=True)
for f in os.listdir(OUT): os.remove(OUT+f)
def grab(f,t=None,last=False,n=None,o='x.png'):
    if n is not None: cmd=['ffmpeg','-v','error','-y','-i',f,'-vf',f'select=eq(n\\,{n}),scale=256:256','-frames:v','1',W+'tmp/'+o]
    else: cmd=['ffmpeg','-v','error','-y']+(['-sseof','-0.1'] if last else (['-ss',str(t)] if t is not None else []))+['-i',f]+(['-update','1'] if last else ['-frames:v','1'])+['-vf','scale=256:256',W+'tmp/'+o]
    subprocess.run(cmd); return Image.open(W+'tmp/'+o).convert('RGB')
def d(a,b): return float(np.abs(np.asarray(a,float)-np.asarray(b,float)).mean())
for n,tgt in [('upgrade','idle'),('activate','idle'),('beast_1','beast_0')]:
    src=W+'src/video_siren_xmas_asteria_crimson_%s.mp4'%n; new=W+'out/video_siren_xmas_asteria_crimson_%s.mp4'%n
    idle=grab(W+'src/video_siren_xmas_asteria_crimson_%s.mp4'%tgt,o='t.png')
    of=grab(src,o='of.png'); ol=grab(src,last=True,o='ol.png')
    nf=grab(new,o='nf.png'); nl=grab(new,last=True,o='nl.png')
    dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',new],capture_output=True,text=True).stdout)
    mids=[grab(new,t=4.9+(dur-4.9)*k/5,o='m%d.png'%k) for k in range(5)]
    fs=[np.asarray(grab(new,n=k,o='q.png'),float) for k in range(114,126)]
    steps=[round(float(np.abs(fs[i+1]-fs[i]).mean()),1) for i in range(len(fs)-1)]
    print(f'{n}: 原 首vs末={d(of,ol):.1f} | 新 首vs末={d(nf,nl):.1f} 新末vs待机首={d(nl,idle):.1f} 新首vs原首={d(nf,of):.1f} dur={dur:.2f} 接缝逐帧差(114-125)={steps}')
    tiles=[ol]+mids+[nl,nf]
    im=Image.new('RGB',(256*len(tiles)+6*(len(tiles)-1),256),(255,0,255))
    for i,t in enumerate(tiles): im.paste(t,(i*262,0))
    im.save(OUT+'fix_%s_原末帧_过渡5帧_新末帧_自身首帧.jpg'%n,quality=88)
