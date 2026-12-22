"""Freeze quota evidence, preserve earlier source versions, inspect live layout."""
import copy,json,re,shutil,urllib.request,subprocess,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from gallery_external_media import sha
from gallery_media_volumes import STATE,write,bind_manifest,make_volume_index
from gallery_test_support import gallery_url
S=Path(__file__).resolve().parent;A=S.parent/'美术资产';E=A/'网页验收_LW第十批准8_20261120';C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117');T=C/'demo/index.html'
assert not STATE.exists(),'Inspect the existing volume ledger; never replace it'
history=json.loads((Path.home()/'.demo-tap4fun-history.json').read_text(encoding='utf-8'));parents=[r for r in history if r.get('source')==str(T.parent)];assert parents and parents[-1]['login'] is True
before=E/'before-volume';before.mkdir(exist_ok=True)
for p in [T,C/'八款游戏_皮肤资源.html',E/'batch.json',E/'inspection.json',E/'gui-evidence.json',E/'upload-folder-response.json',E/'media-deployment-plan.json',*[S/n for n in ['appearance_gallery.html.template','build_resource_hub.py','gallery_external_media.py','prepare_skin_demo.py','gallery_test_support.py']]]:
 dest=before/p.name;assert not dest.exists(),dest;shutil.copyfile(p,dest)
with urllib.request.urlopen('https://demo.tap4fun.com/gamelab-skin-library_c201/media-manifest.json',timeout=30) as response:raw=response.read()
(before/'live-main-media-manifest.json').write_bytes(raw);remote=json.loads(raw)
state={'schema':'gallery_same_origin_media_volumes_v1','parent_url':'https://demo.tap4fun.com/gamelab-skin-library_c201/','login':True,'root_frozen_after_quota':True,'legacy_root_manifest_sha256':sha(before/'live-main-media-manifest.json'),'quota_response':str(before/'upload-folder-response.json'),'files':{r['sha256']:{'sha256':r['sha256'],'url':r['url'],'public_url':r['url'],'volume':'main','bytes':r['bytes'],'uploaded':True} for r in remote['files']},'volumes':[]}
write(STATE,state)
current=json.loads((T.parent/'media-manifest.json').read_text(encoding='utf-8'));current=bind_manifest(current)
volume_pages=[STATE.parent/'volume-sites'/v['name']/'index.html' for v in current['volumes']]
with sync_playwright() as pw:
 b=pw.chromium.launch(headless=True);ctx=b.new_context(viewport={'width':1440,'height':1080});ctx.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}));p=ctx.new_page();p.goto(gallery_url(T),wait_until='domcontentloaded');p.wait_for_selector('#gallery .card');p.screenshot(path=str(before/'desktop.png'))
 observed=p.evaluate('''()=>['#gallery','#detail','#download-index'].map(selector=>{const n=document.querySelector(selector),s=getComputedStyle(n),chain=[];let p=n;while(p){chain.push(p.tagName+(p.id?'#'+p.id:''));p=p.parentElement;}return {path:selector,parent_chain:chain,layout_owner:'existing appearance_gallery.html.template',layout:{display:s.display,width:s.width,overflow:s.overflow},binding_review:'Preserve layout and canonical media hashes; map transport URLs through the frozen same-origin volume ledger.'};})''');b.close()
inspection=json.loads((E/'inspection.json').read_text(encoding='utf-8'));inspection['references'] += [str(before/'appearance_gallery.html.template'),str(before/'desktop.png'),str(before/'upload-folder-response.json')]
inspection['nodes'] += observed
for p in [S/'gallery_media_volumes.py',*volume_pages]:
 if str(p) not in inspection['targets']:inspection['targets'].append(str(p))
write(E/'inspection.json',inspection)
checked=subprocess.run([sys.executable,'-X','utf8',r'C:\ADHD_agent\KB\方法论\tools\gui_sop.py','check','--manifest',str(E/'gui-evidence.json'),'--phase','inspect'],capture_output=True,encoding='utf-8');assert checked.returncode==0,checked.stdout+checked.stderr
for volume in current['volumes']:make_volume_index(volume['name'])
cfg=json.loads((E/'batch.json').read_text(encoding='utf-8'));cfg['upload_archive_path']='E:/KB_归档/竞品图库_已上传tar_20261120/lw-native-approved8-volume-root-20261120.tar.gz';cfg['media_volume_rollover']=True;write(E/'batch.json',cfg)
write(E/'volume-rollover-plan.json',{'result':'PREPARED_PENDING_ROUTE_IMPLEMENTATION','old_main_files':len(remote['files']),'new_volume_names':[v['name'] for v in current['volumes']],'new_routed_files':len(current['volume_routes']),'old_site_and_all_files_retained':True,'company_login':True,'volume_indexes':list(map(str,volume_pages)),'archive_before':str(before)})
print(json.dumps({'result':'PASS','old_main_files':len(remote['files']),'volumes':[v['name'] for v in current['volumes']],'new_routed_files':len(current['volume_routes'])},ensure_ascii=False))
