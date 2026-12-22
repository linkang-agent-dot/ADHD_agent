from pathlib import Path as P
from playwright.sync_api import sync_playwright
import subprocess
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome')
 size={'width':414,'height':896}
 ctx=b.new_context(viewport=size,record_video_dir="clips",record_video_size=size)
 t=ctx.new_page();t.goto(P('全垒打.html').resolve().as_uri())
 t.wait_for_function('places.every(im=>im.naturalWidth>0)')
 t.click('#switch');t.wait_for_selector('dialog[open]',timeout=17500);t.wait_for_timeout(700);v=t.video;ctx.close();file=v.path()
 subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(file),'-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-movflags','+faststart','空中击穿.mp4'],check=True)
 subprocess.run(['ffmpeg','-loglevel','error','-y','-i','空中击穿.mp4','-vf','fps=4,scale=112:-1,tile=8x6','-frames:v','1','air.jpg'],check=True)
