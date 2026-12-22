from pathlib import Path as P
from playwright.sync_api import sync_playwright
import subprocess
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome')
 size={'width':414,'height':896}
 ctx=b.new_context(viewport=size,record_video_dir="clips",record_video_size=size)
 t=ctx.new_page();t.goto(P('全垒打.html').resolve().as_uri())
 t.wait_for_timeout(750)
 t.keyboard.down('Space')
 t.evaluate("""()=>new Promise(resolve=>{function release(){if(Math.abs(pos-target)<.012){window.document.dispatchEvent(new KeyboardEvent('keyup',{code:'Space'}));resolve()}else requestAnimationFrame(release)}requestAnimationFrame(release)})""")
 t.wait_for_selector('.result');print(t.inner_text('.result')[:60]);t.wait_for_timeout(1600)
 t.click('.result .go');t.click('#prizes');t.wait_for_timeout(1600);v=t.video;ctx.close();file=v.path()
 subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(file),'-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-movflags','+faststart','飞行加强版.mp4'],check=True)
 subprocess.run(['ffmpeg','-loglevel','error','-y','-i','飞行加强版.mp4','-vf','fps=2,scale=145:-1,tile=6x5','-frames:v','1','flightcheck.png'],check=True)
