"""Freeze the current approved two static updates and one same-ID replacement."""
import json,os,subprocess,sys
from pathlib import Path
from datetime import datetime
from playwright.sync_api import sync_playwright
from gallery_test_support import gallery_url,wait_gallery_ready,load_gallery_payload
from gallery_external_media import sha
R=Path(__file__).resolve().parent.parent;S=R/'scripts';A=R/'美术资产';C=Path('D:/gamelab_cache/skin_catalog_8games_20261117');STORE=Path('D:/gamelab_cache/skin_gallery_storage_20261120')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
def run(*args):
 r=subprocess.run(list(map(str,args)),capture_output=True,encoding='utf-8',errors='replace');assert r.returncode==0,r.stdout+r.stderr;print(r.stdout[-500:],flush=True)
def main():
 title='SS日间静图2与LW16122已批合批';e=A/('网页验收_'+title+'_20261121');physical=STORE/(title+'_验收');contact=A/'审查接触表/20261121'/title
 if e.exists():assert e.resolve()==physical.resolve() and not (e/'attachment.json').exists() and not (e/'gui-evidence.json').exists()
 else:
  assert not physical.exists();physical.mkdir();[(physical/v).mkdir() for v in ['inputs','browser-temp','contacts']];run('cmd.exe','/d','/c','mklink','/J',e,physical);run('cmd.exe','/d','/c','mklink','/J',contact,physical/'contacts')
 os.environ['TEMP']=os.environ['TMP']=str(physical/'browser-temp')
 sources=[dict(path='D:/CompetitorRender/SSNightSound4_01a1f6a7_20261121/leader已批_Night2_0149/approved_manifest.json',sha256='dd290b64396f6f7d63024cc94b7b6b9c4ec42c4f22ff996ff321fb4ead5c4963',ids=['29200832','29200690'],key_prefix='State_of_Survival-skin-',role='day_default_static'),dict(path='D:/CompetitorRender/LWLight_01a1f6a7_20261120/LW新增待核16122_2348/leader已批_16122_0156/approved_manifest.json',sha256='f88c91ce74d0c3280634bb49aaebfe31300fdb466edffe7ad7575bed0c59e195',ids=['16122'],key_prefix='last_war-skin-',role='lighting_replacement')]
 for s in sources:assert sha(s['path'])==s['sha256'];snap=e/'inputs'/('approval_'+s['sha256']+'.json');snap.write_bytes(Path(s['path']).read_bytes())
 keys=[s['key_prefix']+i for s in sources for i in s['ids']];policy=read(A/'网页接库_批验收节奏_20261119.json');assert policy['published_batches_since_full_regression']==0 and datetime.now().astimezone()<datetime.fromisoformat(policy['next_full_web_regression_due_at'])
 authority='11-20 18:57恢复全部已批接库；11-21 01:49 SS832/690原生日间静图获批（保has_dynamic=true及夜效未还原）；01:56 LW16122同ID受光修复获批（旧侧有损MP4参照、原154不重开）。';auth=e/'inputs/leader_dispatch.md';auth.write_text(authority,encoding='utf-8')
 scope=dict(result='EXACT_FROZEN_APPROVED_SOURCE_VERSIONS',approved_keys=keys,quality_warning_ids=[],sources=sources,authority=dict(leader_dispatch=str(auth)),authority_label=authority);write(e/'approved_scope.json',scope);write(e/'keys.json',dict(keys=keys,scope_SHA=sha(e/'approved_scope.json')))
 cfg=dict(title=title,evidence_dir=str(e),ids=[k.rsplit('-',1)[-1] for k in keys],explicit_mixed_keys=keys,ss_keys=keys[:2],expected_A=528,expected_D=12,expected_new_A_B_C=[0,0,0],expected_replacements=1,expected_batches_since_full=1,full_regression=False,expected_remaining_pending=0,quality_warning_ids=[],excluded_ids=[],new_verified_static_appearances=2,production_new_assets=0,authority_label=authority,selection_note='静图首次网页接入2，不重复计生产或GIF新增；保has_dynamic是，日间默认形态/夜效未还原。16122只替换媒体，保原名称/标签/旧媒体；有损MP4不是原PNG，不宣称逐组件时钟等价。',contact_name='../20261121/'+title+'/contact_sheet',marker=title+'-accepted',attach_script='attach_approved_default_stills_and_lighting.py',verifier_script='verify_approved_default_stills_and_lighting.py',close_script='close_lw_configured_batch.py',new_media_storage_drive='D',media_archive_mode='memory',extra_acceptance_proofs=['verified-scope-local/verification.json','verified-scope-online/verification.json','abc-local/verification.json','abc-online/online-verification.json'],lighting_cover_registry_keys=[],ss_native_receipt='D:/CompetitorRender/SSNightSound4_01a1f6a7_20261121/原生作业/20261120-173928-545b57/out/receipt.json',lw_preparation='D:/CompetitorRender/LWLight_01a1f6a7_20261120/LW新增待核16122_2348/准备回执.json',lw_native_receipt='D:/CompetitorRender/LWLight_01a1f6a7_20261120/LW新增待核16122_2348/原生作业/20261120-175110-742202/out/receipt.json',upload_archive_path=str(STORE/'uploaded_archives'/(title+'-20261121.tar.gz')));write(e/'batch.json',cfg)
 for source,target in [(C/'demo/media-manifest.json',e/'inputs/media-manifest-before.json'),(A/'核心四类_进度矩阵_20261120.json',e/'before-matrix.json')]:target.write_bytes(source.read_bytes())
 write(e/'construction_records_before.json',load_gallery_payload(C/'demo/index.html').get('construction_records',[]));write(e/'interface-batch.json',dict(construction_groups=True))
 qpath=A/'网页接库_待接队列_20261119.json';q=read(qpath);assert q['approved_pending_keys']==0;write(e/'inputs/queue-before.json',q)
 run(sys.executable,'-X','utf8',S/cfg['attach_script'],'--evidence-dir',e)
 prior=read(A/'网页验收_SS兽骨月城10与LW15011合批_20261121/inspection.json');prior['references']=[str(auth),str(A/'外显预览_审查合格标准.md')];prior['targets']=list(dict.fromkeys(prior['targets']+[str(S/n) for n in ['attach_approved_default_stills_and_lighting.py','verify_approved_default_stills_and_lighting.py','core_appearance_scope.py']]+[str(e/n) for n in ['batch.json','approved_scope.json','keys.json']]))
 with sync_playwright() as pw:
  b=pw.chromium.launch(headless=True);ctx=b.new_context(viewport=dict(width=1440,height=1080));ctx.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}));p=ctx.new_page();p.goto(gallery_url(C/'demo/index.html',verified=True));wait_gallery_ready(p);prior['nodes']=[]
  for selector in ['#gallery','#detail','#verified-count','#construction-section']:
   prior['nodes'].append(dict(path=selector,parent_chain=['html','body','main',selector],layout_owner='Existing lazy gallery; original default PNG and same-ID media projection',layout=p.locator(selector).evaluate('(n)=>({tag:n.tagName,parent:n.parentElement.tagName,display:getComputedStyle(n).display,width:n.getBoundingClientRect().width})'),binding_review=cfg['selection_note']))
  p.screenshot(path=str(e/'before.png'));b.close()
 write(e/'inspection.json',prior);run(sys.executable,'-X','utf8','C:/ADHD_agent/KB/方法论/tools/gui_sop.py','begin','--session-id','01a1ef08-691e-78f2-a20e-5c4421016f27','--manifest',e/'gui-evidence.json','--name',title,'--view','approved_ss_counts','--view','approved_login');g=read(e/'gui-evidence.json');g['inspection']=str(e/'inspection.json');write(e/'gui-evidence.json',g)
 q['approved_pending']=[dict(game='mixed',keys=keys,state=authority,scope_resolution=str(e/'approved_scope.json'))];q.update(approved_pending_batches=1,approved_pending_keys=3,observed_at=datetime.now().astimezone().isoformat());write(qpath,q);print('FROZEN_INSPECTED',e)
if __name__=='__main__':main()
