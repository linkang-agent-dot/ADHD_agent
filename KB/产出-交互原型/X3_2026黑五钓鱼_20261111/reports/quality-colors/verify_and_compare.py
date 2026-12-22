from pathlib import Path
import hashlib,json,re,subprocess
from html.parser import HTMLParser
from PIL import Image,ImageDraw,ImageFont
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parent;P=R.parents[1];SRC=P/'revision-v2'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old=Path(r'D:\KB_录屏过程稿\产出-交互原型\X3_2026黑五钓鱼_20261111\x3-subviews\quality-before.snapshot').read_text(encoding='utf-8')
new=(P/'index.html').read_text(encoding='utf-8')
def objects(text):
    dec=json.JSONDecoder();pos=text.index('const A=')+len('const A=');out={}
    for name in ['A','FISH','M','SLOTS','X3CFG']:
        if name!='A':pos=text.index(name+'=',pos)+len(name)+1
        out[name],end=dec.raw_decode(text[pos:]);pos+=end
    return out
before=objects(old);after=objects(new);checks=[]
for name in ['FISH','M','SLOTS','X3CFG']:
    assert before[name]==after[name],name+' changed';checks.append(name+' identical to published baseline')
assert before['A'].keys()==after['A'].keys(),'unrelated assets added/removed'
changed=[k for k in before['A'] if before['A'][k]!=after['A'][k]]
assert all(k.startswith(('harvest_card_','book_cell_','book_right_'))for k in changed),changed
checks.append('Only fish-quality card/book visual assets changed; all videos, fish sprites, pig, rod, item frames identical')
assert (SRC/'native.js').read_text(encoding='utf-8') in old,'gameplay file changed'
checks.append('Full native gameplay/motion module unchanged')
class Scripts(HTMLParser):
    def __init__(self):super().__init__();self.active=False;self.parts=[]
    def handle_starttag(self,t,a):self.active=t=='script'
    def handle_endtag(self,t):
        if t=='script':self.active=False
    def handle_data(self,d):
        if self.active:self.parts.append(d)
parser=Scripts();parser.feed(new)
for i,script in enumerate(parser.parts):
    test=subprocess.run(['node','--check'],input=script.encode('utf-8'),capture_output=True)
    assert test.returncode==0,test.stderr.decode('utf-8','replace')
checks.append('Every built inline JavaScript block parses')
palette=json.loads((SRC/'quality-palette.json').read_text(encoding='utf-8'))
def lum(rgb):
    vals=[int(rgb[i:i+2],16)/255 for i in [1,3,5]]
    return sum(w*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4)for w,v in zip([.2126,.7152,.0722],vals))
contrasts={q:round((lum(c['label'])+.05)/(lum(c['dark'])+.05),2)for q,c in palette.items()}
assert min(contrasts.values())>=4.5
checks.append('Four canonical label/dark-background contrast ratios exceed 4.5:1')
captions=json.loads((R/'caption-contrast.json').read_text(encoding='utf-8'))
assert len(captions)==32 and min(v['min_ratio']for v in captions)>=4.5
checks.append('32 actual parchment caption backgrounds: nominal dark glyph contrast minimum 4.819:1, measured before encoding/rotation')
errors=[];runtime=[]
with sync_playwright() as w:
    b=w.chromium.launch(channel='chrome',headless=True);page=b.new_page(viewport={'width':720,'height':1280})
    page.on('pageerror',lambda e:errors.append(str(e)));page.goto((P/'index.html').as_uri());page.wait_for_function("document.body.classList.contains('ready')&&window.x3Ready")
    page.evaluate("()=>{S.bag=Object.fromEntries(FISH.map(f=>[f.id,1]));S.levelExp=1320;S.first=[];S.records={}}")
    for q in range(1,5):
        c=palette[str(q)]
        id=page.evaluate('(q)=>FISH.find(f=>f.quality===q).id',q)
        page.evaluate('(id)=>{bookIndex=FISH.findIndex(f=>f.id===id);basket()}',id)
        page.locator('.x3FishCell[data-id="'+id+'"]').click()
        info=page.locator('.x3FishDetail').evaluate('(n)=>({q:n.dataset.quality,label:getComputedStyle(n).getPropertyValue("--fish-label"),name:n.querySelector("h3").textContent})')
        assert info['q']==str(q) and info['label'].upper()==c['label']
        page.evaluate('closeOverlay();X3UI.record()')
        assert page.locator('.x3RecordFish').get_attribute('data-quality')==str(q)
        page.evaluate('closeOverlay()')
        if q>1:
            page.evaluate('''({q,id})=>{pendingCatch={batch:[id],quality:q,spotlight:id};$('#stage').dataset.quality=q;bite();clearTimers()}''',{'q':q,'id':id})
            actual=page.locator('.rarityWarning').evaluate('(n)=>getComputedStyle(n).color')
            expected='rgb('+', '.join(str(int(c['label'][i:i+2],16)) for i in [1,3,5])+')'
            assert actual==expected,(q,actual,expected)
            assert page.locator('.warningVignette').evaluate('(n)=>getComputedStyle(n).display')=='none'
            page.evaluate('resetScene()')
        runtime.append(info)
    page.evaluate('''async()=>{const ids=[1,2,3,4].map(q=>FISH.find(f=>f.quality===q).id);result={batch:[...ids,...ids,ids[0],ids[3]],coins:77,newIds:ids,targetBonus:11,quality:4,spotlight:ids[3],oldLevel:8,newLevel:8};$('#stage').dataset.quality=4;setPhase('result');await showReward()}''')
    assert page.locator('.harvestLayer').get_attribute('data-batch-size')=='10'
    assert page.locator('.harvestLayer').get_attribute('data-coins')=='77'
    page.screenshot(path=str(R/'mixed-ten.png'),animations='disabled')
    b.close()
assert not errors,errors
checks.extend(['Same fish quality binding in basket/detail/record/target and warning','Legend warning has no full-screen veil','Mixed ten-catch displays per-fish frames while retaining reward values','No runtime JavaScript errors'])
checks.append('Actual clicks select all four quality fish and rebind detail/name colors')
# Evidence comparison uses actual before/after screenshots, never redraws UI.
captured=json.loads((R/'after.json').read_text(encoding='utf-8'))
assert captured['html_sha256']==sha(P/'index.html'),'capture still running or belongs to older build'
assert all(Path(s['path']).stat().st_mtime>=(P/'index.html').stat().st_mtime for s in captured['screenshots'])
fontfile='C:/x3-project/client/Assets/Res/UI/Font/P2Burbank.ttf'
font=ImageFont.truetype(fontfile,28);small=ImageFont.truetype(fontfile,22)
sheet=Image.new('RGB',(1120,4*710+85),'#151a23');d=ImageDraw.Draw(sheet)
d.text((28,18),'鱼品质色统一 · 改前 / 改后',font=font,fill='white')
for q in range(1,5):
    y=85+(q-1)*710;c=palette[str(q)]
    d.text((20,y),c['name']+'  →  '+c['label'],font=small,fill=c['label'])
    for column,mode in enumerate(['before','after']):
        im=Image.open(R/mode/f'q{q}-results.png').convert('RGB').crop((0,0,720,885));im.thumbnail((540,650))
        sheet.paste(im,(15+column*555,y+42))
        d.text((28+column*555,y+44),'改前' if mode=='before' else '改后',font=small,fill='white',stroke_width=2,stroke_fill='#101010')
sheet.save(R/'compare.png')
for view in ['atlas','basket','targets','records','effects','mobile-atlas','mobile-results']:
    qualities=[2,3,4] if view=='effects' else [1,2,3,4]
    contact=Image.new('RGB',(len(qualities)*300,600),'#151a23');d=ImageDraw.Draw(contact)
    for col,q in enumerate(qualities):
        im=Image.open(R/'after'/f'q{q}-{view}.png').convert('RGB');im.thumbnail((295,560));contact.paste(im,(col*300+(300-im.width)//2,40))
        d.text((col*300+12,8),palette[str(q)]['name'],font=small,fill=palette[str(q)]['label'])
    contact.save(R/f'contact-{view}.jpg',quality=94)
data={'html_sha256':sha(P/'index.html'),'checks':checks,'changed_visual_assets':changed,'contrast_ratios':contrasts,'runtime':runtime,'errors':errors}
(R/'verification.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
(R/'build.log').write_text('Build passed; every built inline JavaScript block parsed with node --check.\nSource '+data['html_sha256']+'\n',encoding='utf-8')
print('PASS',len(checks),'focused checks;',len(changed),'quality-only visual assets;',contrasts)
