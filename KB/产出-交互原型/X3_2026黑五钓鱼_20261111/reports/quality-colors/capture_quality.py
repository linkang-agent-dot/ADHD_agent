from pathlib import Path
import argparse,base64,hashlib,io,json,shutil,subprocess
from PIL import Image
from playwright.sync_api import sync_playwright

R=Path(__file__).resolve().parent;P=R.parents[1];SRC=P/'revision-v2'
def run(mode):
    out=R/mode;out.mkdir(exist_ok=True)
    if mode=='before':
        old=Path(r'D:\KB_录屏过程稿\产出-交互原型\X3_2026黑五钓鱼_20261111\x3-subviews\quality-before.snapshot')
        shutil.copyfile(P/'index.html',old)
        source='client/Assets/Scripts/UI/Actv/FishingGame/FishingGameQualityArt.cs'
        frozen=subprocess.check_output(['git','-C','C:/x3-project','show','f6c7136e730eebc837eb6152f41d4e798a064cd2:'+source])
        (R/'FishingGameQualityArt.cs.txt').write_bytes(frozen)
    observations=[];errors=[];shots=[]
    with sync_playwright() as w:
        b=w.chromium.launch(channel='chrome',headless=True)
        page=b.new_page(viewport={'width':720,'height':1280})
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto((P/'index.html').as_uri())
        page.wait_for_function("document.body.classList.contains('ready')&&window.x3Ready",timeout=60000)
        page.add_style_tag(content='#gmBar,#toolsToggle,#tools{display:none!important}')
        page.evaluate("()=>{fit();S.bag=Object.fromEntries(FISH.map(f=>[f.id,1]));S.first=[];S.levelExp=1320;S.records=Object.fromEntries(FISH.map(f=>[f.id,100]));}")
        # Save exact bound visual modules for source-level resource inspection.
        if mode=='before':
            for key in ['book_right_0',*[f'x3_item_frame_{i}' for i in range(2,6)]]:
                data=page.evaluate('(k)=>A[k]',key)
                Image.open(io.BytesIO(base64.b64decode(data.split(',')[1]))).save(R/(key+'.png'))
        ids=page.evaluate('[1,2,3,4].map(q=>FISH.find(f=>f.quality===q).id)')
        def snap(q,view):
            page.wait_for_function("[...document.querySelectorAll('img[src]')].every(x=>x.complete&&x.naturalWidth>0)")
            page.wait_for_timeout(120)
            file=out/f'q{q}-{view}.png';page.screenshot(path=str(file),animations='disabled')
            shots.append({'q':q,'view':view,'path':str(file)})
            for sel in ['.harvestCard','.bookFishCell','.bookRight','.x3FishCell','.x3FishDetail h3','#targetArt','.x3RecordFish','.rarityWarning']:
                if page.locator(sel).count():
                    observations.append(page.locator(sel).first.evaluate('''(n,meta)=>{let s=getComputedStyle(n),p=[];for(let a=n.parentElement;a&&p.length<6;a=a.parentElement)p.push(a.tagName+'#'+a.id+'.'+a.className);let r=n.getBoundingClientRect();return {...meta,path:n.tagName+'#'+n.id+'.'+n.className,parent_chain:p,layout_owner:n.parentElement?.className||n.parentElement?.id,layout:{position:s.position,color:s.color,background:s.backgroundColor,borderColor:s.borderColor,width:r.width,height:r.height,left:r.x,top:r.y,fontSize:s.fontSize,overflow:s.overflow,transform:s.transform},binding_review:{src:n.getAttribute('src')?.startsWith('data:')?'embedded image':n.getAttribute('src')?.slice(0,80)||'DOM text/inline native sprite',fish:n.dataset.id||n.dataset.fish||null}}}''',{'q':q,'view':view}))
        for q,id in enumerate(ids,1):
            page.evaluate('''({id,q})=>{resetScene();closeOverlay();bookIndex=FISH.findIndex(f=>f.id===id);bookPage=Math.floor(bookIndex/8);X3UI.selectedFish=id;$('#stage').dataset.quality=q;S.orderFishIds=[id,...FISH.filter(f=>f.id!==id).slice(0,2).map(f=>f.id)];S.targetHits=[];persist()}''',{'id':id,'q':q})
            page.wait_for_function("X3UI.events.filter(e=>e.view==='targets-painted').at(-1)?.fish[0]===S.orderFishIds[0]")
            snap(q,'targets')
            page.evaluate('book()');snap(q,'atlas');page.evaluate('closeOverlay()')
            page.evaluate('basket()');snap(q,'basket');page.evaluate('closeOverlay()')
            page.evaluate('X3UI.record()');snap(q,'records');page.evaluate('closeOverlay()')
            page.evaluate('''async({q,id})=>{result={batch:[id,...FISH.filter(f=>f.id!==id).filter((f,i)=>i===0).map(f=>f.id)],coins:22,newIds:[id],targetBonus:11,quality:q,spotlight:id,oldLevel:8,newLevel:8,worldRecord:null};setPhase('result');await showReward()}''',{'q':q,'id':id})
            snap(q,'results');page.evaluate('closeOverlay();resetScene()')
            if q>1:
                page.evaluate('''({q,id})=>{pendingCatch={batch:[id],quality:q,spotlight:id};$('#stage').dataset.quality=q;bite();clearTimers()}''',{'q':q,'id':id})
                snap(q,'effects');page.evaluate('resetScene()')
        # User requested mobile proportions in this color-only round.
        page.set_viewport_size({'width':375,'height':812});page.evaluate('fit()')
        for q,id in enumerate(ids,1):
            page.evaluate('''({id,q})=>{resetScene();closeOverlay();bookIndex=FISH.findIndex(f=>f.id===id);bookPage=Math.floor(bookIndex/8);$('#stage').dataset.quality=q;book()}''',{'id':id,'q':q})
            snap(q,'mobile-atlas');page.evaluate('closeOverlay()')
            page.evaluate('''async({q,id})=>{result={batch:[id],coins:22,newIds:[id],targetBonus:0,quality:q,spotlight:id,oldLevel:8,newLevel:8};setPhase('result');await showReward()}''',{'q':q,'id':id})
            snap(q,'mobile-results');page.evaluate('closeOverlay();resetScene()')
        b.close()
    assert not errors,errors
    report={'mode':mode,'html_sha256':hashlib.sha256((P/'index.html').read_bytes()).hexdigest(),'fish_ids':ids,'screenshots':shots,'nodes':observations,'errors':errors}
    (R/(mode+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    if mode=='before':
        targets=[SRC/f for f in ['build_v2.py','reward_modules.py','reward.js','x3_views.js','quality-palette.json','fish_quality.js','fish_quality.css','quality_modules.py']]+[P/'index.html']
        inspection={'references':[str(R/'FishingGameQualityArt.cs.txt'),str(P/'reports/x3-subviews/参考页做法要点.md'),str(P/'reports/x3-subviews/inspection.json')],'targets':[str(v)for v in targets],'nodes':observations}
        (R/'inspection.json').write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8')
        manifest=json.loads((R/'gui-evidence.json').read_text(encoding='utf-8'));manifest['inspection']=str(R/'inspection.json');manifest['targets']={str(t):hashlib.sha256(t.read_bytes()).hexdigest() for t in targets if t.exists()};(R/'gui-evidence.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    print(mode,'captured',len(shots),'states;',len(observations),'layout/binding records',flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['before','after']);run(ap.parse_args().mode)
