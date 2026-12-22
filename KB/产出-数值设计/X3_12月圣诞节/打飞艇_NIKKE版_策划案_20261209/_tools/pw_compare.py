# 逐帧对比：虚拟时钟驱动 demo（requestAnimationFrame/performance.now 由脚本推进），每 1/30 秒截一张，和 NIKKE 片段左右并排
# 用法：python pw_compare.py <url> <out.mp4> <nikke.mp4> <start> <dur> ["0.43:down,1.37:up,3.1:down"]
import sys,asyncio,os,subprocess,shutil
from playwright.async_api import async_playwright
url,out,nk,ns,nd=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]),float(sys.argv[5])
ev=[(float(a),b) for a,b in (x.split(':') for x in (sys.argv[6] if len(sys.argv)>6 else '0.43:down,1.37:up,3.1:down').split(','))]
fr=out+'_frames';shutil.rmtree(fr,ignore_errors=True);os.makedirs(fr)
INIT="""(()=>{let vt=1000;let q=[];const rn=performance.now.bind(performance);let manual=false;
window.__vt={start(){manual=true;},step(ms){vt+=ms;const c=q;q=[];c.forEach(f=>f(vt))}};
performance.now=()=>manual?vt:(vt=rn());
const raf=window.requestAnimationFrame.bind(window);window.requestAnimationFrame=f=>{if(manual){q.push(f);return 1}return raf(t=>f(performance.now()))};})()"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();pg=await b.new_page(viewport={'width':1300,'height':1000})
    await pg.add_init_script(INIT);await pg.goto(url);await pg.wait_for_timeout(3000)
    bb=await (await pg.query_selector('#phone')).bounding_box();clip=dict(x=bb['x'],y=bb['y'],width=bb['width'],height=bb['height'])
    await pg.mouse.move(bb['x']+300,bb['y']+270);await pg.evaluate('__vt.start()');await pg.wait_for_timeout(100)
    n=int(round(nd*30));ei=0
    for i in range(n):
      t=i/30
      while ei<len(ev) and ev[ei][0]<=t+1e-6:
        await (pg.mouse.down() if ev[ei][1]=='down' else pg.mouse.up());ei+=1
      await pg.evaluate('__vt.step(1000/30)')
      await pg.screenshot(path=f'{fr}/{i:04d}.png',clip=clip)
    await b.close()
asyncio.run(main())
subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{ns}','-t',f'{nd}','-i',nk,'-framerate','30','-i',f'{fr}/%04d.png','-filter_complex',
 '[0:v]crop=480:853:0:183,scale=540:960,fps=30,setpts=PTS-STARTPTS[a];[1:v]scale=540:960,setpts=PTS-STARTPTS[b];[a][b]hstack=inputs=2[s]',
 '-map','[s]','-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','20',out],check=True)
print('done',out)
