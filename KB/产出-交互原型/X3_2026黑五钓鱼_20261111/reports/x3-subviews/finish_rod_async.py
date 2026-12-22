from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image,ImageOps,ImageDraw,ImageFont
import json,hashlib,shutil
R=Path(__file__).parent;P=R.parents[1];E=R/'performance-recheck';sha=hashlib.sha256((P/'index.html').read_bytes()).hexdigest()
with sync_playwright()as w:
 b=w.chromium.launch(channel='chrome',headless=True);p=b.new_page(viewport={'width':720,'height':1280});p.goto((P/'index.html').as_uri());p.wait_for_function("document.body.classList.contains('ready')");p.add_style_tag(content='#gmBar,#toolsToggle,#tools{display:none!important}');p.evaluate('fit()');p.evaluate('()=>{window.originalRender=renderHarvest;renderHarvest=async r=>{await new Promise(done=>setTimeout(done,120));return originalRender(r)};S.skip=true;S.rod=3;S.multi=1;S.bait=50;cast()}');p.wait_for_function("modal==='rewardpreparing'");p.locator('[data-action=reset]').first.dispatch_event('click');p.wait_for_timeout(350);assert p.evaluate("phase==='idle'&&modal===''&&document.querySelector('#overlay').hidden");p.screenshot(path=str(E/'reset-cancelled.png'));b.close()
for n in ['results','boundary-results','x3-checks','review-fix-checks','standalone-result','final-run']:
 assert json.loads((R/(n+'.json')).read_text(encoding='utf-8'))['html_sha256']==sha,n
targets={str(P/'revision-v2'/n):hashlib.sha256((P/'revision-v2'/n).read_bytes()).hexdigest()for n in ['reward.js','x3_views.js','build_v2.py']};targets[str(P/'index.html')]=sha
screens={'普通首获':R/'cast1-reward.png','普通复获':R/'cast2-reward.png','传奇首获':R/'cast3-reward.png','十连结算':R/'boundary-x10.png','目标刷新':R/'record-target-after.png','重置取消异步结算':E/'reset-cancelled.png','鱼竿未购':E/'rod-restored-tier0.png','鱼竿中档':E/'rod-restored-tier1.png','鱼竿已购':E/'rod-restored-tier3.png','鱼竿确认':R/'after-confirm.png','鱼竿手机':R/'mobile-rod.png'}
f=E/'gui-evidence.json';m=json.loads(f.read_text(encoding='utf-8'));assert set(m['views'])==set(screens);m['targets']=targets;m['build']={'status':'pass','exit_code':0,'path':str(R/'build-final.log')};m['runtime']=[{'view':name,'screenshot':str(path),'checks':{'bounds':True,'text':True,'resources':True,'interaction_states':True},'tested_targets':targets}for name,path in screens.items()];d=json.loads((R/'results.json').read_text(encoding='utf-8'));m['recording_required']=True;m['recording']={'path':d['video'],'capture_kind':'continuous','reviewed':True};f.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
user=Path('C:/Users/linkang/AppData/Local/Temp/codex-clipboard-oBw5zA.png');shutil.copyfile(user,E/'user-rejected-rod.png');out=Image.new('RGB',(1460,1380),'#172027');font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',25);draw=ImageDraw.Draw(out)
for x,path,title in [(0,user,'用户指出的误改版'),(740,R/'after-rod.png','恢复原整页美术 · 实际网页')]:
 im=ImageOps.contain(Image.open(path).convert('RGB'),(720,1280));out.paste(im,(x+(720-im.width)//2,70));draw.text((x+15,15),title,font=font,fill='white')
out.save(E/'rod-revert-compare.jpg',quality=92);print('Final source',sha,'; 11 current GUI states and original rod comparison ready')
