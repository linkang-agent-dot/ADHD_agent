from playwright.sync_api import sync_playwright
from pathlib import Path as P
import subprocess
url=P('minghao-demo.url').read_text().split('URL=')[1].strip().replace('#a0','#a3')
P('明昊-超级全垒打.url').write_text('[InternetShortcut]\nURL='+url+'\n')
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome')
 size=dict(width=1280,height=720)
 c=b.new_context(viewport=size,record_video_dir='p2demo',record_video_size=size,service_workers='block')
 c.route('**/*',lambda r:r.abort())
 t=c.new_page();t.set_default_timeout(12000)
 text=P('minghao.snapshot').read_text(encoding='utf8')
 raw=text.split('id="act3">',1)[1].split('</script>',1)[0].replace(r'<\/script','</script').replace(r'<\!--','<!--')
 assert '<title>超级全垒打' in raw or 'id="hitBtn"' in raw
 t.set_content(raw,timeout=45000)
 hit=t.locator('#hitBtn')
 hit.wait_for();print(t.title(),hit.inner_text()[:40],flush=True)
 t.wait_for_timeout(1100);t.screenshot(path='明昊原型.png')
 t.keyboard.press('5');t.wait_for_timeout(800);hit.click()
 t.wait_for_timeout(3900);t.screenshot(path='明昊原型飞行.png');t.wait_for_timeout(9350)
 v=t.video;c.close()
 subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(v.path()),'-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart','P2明昊原型实录_本次补录.mp4'],check=True)
 subprocess.run(['ffmpeg','-loglevel','error','-y','-i','P2明昊原型实录_本次补录.mp4','-vf','fps=1,scale=240:-2,tile=4x5','-frames:v','1','p2check.png'],check=True)

