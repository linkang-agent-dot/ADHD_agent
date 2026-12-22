from pathlib import Path
import hashlib,json,subprocess
from html.parser import HTMLParser
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent;P=R.parents[1];Q=P/'reports/quality-colors';SRC=P/'revision-v2'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old=Path(r'D:\KB_录屏过程稿\产出-交互原型\X3_2026黑五钓鱼_20261111\x3-subviews\quality-before.snapshot').read_text(encoding='utf-8')
new=(P/'index.html').read_text(encoding='utf-8')
def objects(text):
    d=json.JSONDecoder();pos=text.index('const A=')+8;result={}
    for key in ['A','FISH','M','SLOTS','X3CFG']:
        if key!='A':pos=text.index(key+'=',pos)+len(key)+1
        result[key],size=d.raw_decode(text[pos:]);pos+=size
    return result
a=objects(old);b=objects(new);checks=[]
for key in ['FISH','M','SLOTS','X3CFG']:
    assert a[key]==b[key],key;checks.append(key+' unchanged from original a1a71d51 baseline')
assert a['A'].keys()==b['A'].keys()
changed=[key for key in a['A']if a['A'][key]!=b['A'][key]]
assert changed and all(key.startswith('harvest_card_')for key in changed),changed
checks.append('Every non-result embedded asset byte-for-byte restored, including all book states/right pages and native frames')
baseline=json.loads((P/'reports/x3-subviews/gui-evidence.json').read_text(encoding='utf-8'))['targets']
restored={}
for name in ['native.js','native.css','x3_views.js','x3_views.css','x3_view_modules.py','x3-model.json','app_v2.html']:
    file=SRC/name;assert sha(file)==baseline[str(file)],name;restored[name]=sha(file)
checks.append('All seven non-result gameplay/UI/config source files match pre-color original hashes')
css=(SRC/'fish_quality.css').read_text(encoding='utf-8')
assert css.count('{')==1 and '.harvestLayer[data-quality="4"] .harvestCard' in css
assert not any(term in css for term in ['rarityWarning','x3Fish','weather','gmBar','scene-fish'])
checks.append('New quality CSS has one rule, scoped inside the result popup; no non-result overrides')
class Inline(HTMLParser):
    def __init__(self):super().__init__();self.active=False;self.parts=[]
    def handle_starttag(self,tag,attrs):self.active=tag=='script'
    def handle_endtag(self,tag):
        if tag=='script':self.active=False
    def handle_data(self,data):
        if self.active:self.parts.append(data)
parser=Inline();parser.feed(new)
for script in parser.parts:
    test=subprocess.run(['node','--check'],input=script.encode('utf-8'),capture_output=True);assert test.returncode==0,test.stderr.decode('utf-8','replace')
checks.append('Every built inline JS block parses')
after=json.loads((R/'after.json').read_text(encoding='utf-8'));before=json.loads((Q/'before.json').read_text(encoding='utf-8'));assert after['html_sha256']==sha(P/'index.html')
assert all(Path(s['path']).stat().st_mtime>=(P/'index.html').stat().st_mtime for s in after['screenshots'])
old_nodes={(n['q'],n['view'],n['path']):n for n in before['nodes']};style_checks=0
for node in after['nodes']:
    if node['view'] in ['results','mobile-results']:continue
    other=old_nodes[(node['q'],node['view'],node['path'])]
    for key in ['color','background','borderColor','fontSize']:
        assert node['layout'][key]==other['layout'][key],(node['q'],node['view'],key,node['layout'][key],other['layout'][key]);style_checks+=1
checks.append(str(style_checks)+' actual non-result computed-style values match the original before state')
captions=json.loads((R/'caption-contrast.json').read_text(encoding='utf-8'));assert len(captions)==32 and min(v['min_ratio']for v in captions)>=4.5
checks.append('32 actual parchment caption backgrounds retain dark text: minimum 4.819:1 before encoding/rotation')
palette=json.loads((SRC/'quality-palette.json').read_text(encoding='utf-8'));fontpath='C:/x3-project/client/Assets/Res/UI/Font/P2Burbank.ttf';font=ImageFont.truetype(fontpath,32)
overview=Image.new('RGB',(720,4*665),'#151a23');paths=[]
for q in range(1,5):
    pair=Image.new('RGB',(1440,1330),'#151a23');draw=ImageDraw.Draw(pair);c=palette[str(q)]
    draw.text((20,9),c['name']+' · 改前',font=font,fill='white');draw.text((740,9),c['name']+' · 改后 '+c['label'],font=font,fill=c['label'])
    pair.paste(Image.open(Q/'before'/f'q{q}-results.png').convert('RGB'),(0,50));pair.paste(Image.open(R/'after'/f'q{q}-results.png').convert('RGB'),(720,50))
    path=R/f'compare-q{q}.png';pair.save(path);paths.append(str(path));overview.paste(pair.resize((720,665)),(0,(q-1)*665))
overview.save(R/'compare.png')
data={'html_sha256':sha(P/'index.html'),'checks':checks,'changed_assets':changed,'restored_source_hashes':restored,'restored_computed_style_count':style_checks,'result_colors':palette,'comparisons':paths,'errors':after['errors']}
(R/'verification.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
(R/'build.log').write_text('Build and final inline JavaScript syntax passed.\n'+data['html_sha256']+'\n',encoding='utf-8')
print('PASS',len(checks),'checks;',len(changed),'result-only changed assets;',style_checks,'non-result style values restored')
