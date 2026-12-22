"""Preserve an original Siren video; add selective gold emission, no geometry edits.
Preview only. Keep both blend inputs RGB: blending YUV screen creates a purple cast.
"""
import argparse,subprocess
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
assert a.source.is_file() and not a.output.exists()
mask='gt(r(X,Y),g(X,Y)*1.04)*lt(r(X,Y),g(X,Y)*1.85)*gt(g(X,Y),b(X,Y)*1.25)*gt(g(X,Y),80)*gt(lt(X,W*0.34)+gt(Y,H*0.60)+lt(Y,H*0.12),0)'
f="[0:v]format=gbrp,split=2[base][light];[light]geq=r='if("+mask+",r(X,Y)*0.6,0)':g='if("+mask+",g(X,Y)*0.4,0)':b='0',gblur=sigma=9[glow];[base][glow]blend=all_mode=screen:all_opacity=0.65,format=yuv420p[out]"
subprocess.run(['ffmpeg','-v','error','-i',str(a.source),'-filter_complex',f,'-map','[out]','-an','-c:v','libx264','-crf','18','-preset','fast',str(a.output)],check=True)
