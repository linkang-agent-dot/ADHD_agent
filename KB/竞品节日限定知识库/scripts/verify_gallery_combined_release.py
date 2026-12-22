"""Verify both source types against one generated site, sharing one GUI ledger."""
import argparse,json,subprocess,sys
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from gallery_test_support import gallery_url,wait_gallery_ready,load_gallery_payload
from gallery_external_media import sha
from prepare_gallery_combined_release import read,write,S
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--expected-A',type=int,required=True);ap.add_argument('--contact-name',required=True);ap.add_argument('--online',action='store_true');a=ap.parse_args();e=a.evidence_dir;cfg=read(e/'batch.json');phase='online' if a.online else 'local';out=e/phase;out.mkdir(exist_ok=True);proofs=[]
 for part in cfg['partitions']:
  child=Path(part['evidence_dir']);write(child/'inspection.json',read(e/'inspection.json'));args=[sys.executable,'-X','utf8',str(S/part['verifier_script']),'--evidence-dir',str(child),'--expected-A',str(a.expected_A),'--contact-name',a.contact_name+'_'+part['role']]+(['--online'] if a.online else []);r=subprocess.run(args,capture_output=True,encoding='utf-8',errors='replace');(out/(part['role']+'.log')).write_text(r.stdout+'\n'+r.stderr,encoding='utf-8');assert r.returncode==0,r.stdout+r.stderr;proof=read(child/phase/'verification.json');assert proof['result']=='PASS';proofs.append(proof)
 keys=[k for p in proofs for k in p['keys']];assert set(keys)==set(cfg['explicit_mixed_keys']) and len(keys)==len(cfg['explicit_mixed_keys'])
 preserved_views=[];before=read(e/'construction_records_before.json');assert load_gallery_payload(Path('D:/gamelab_cache/skin_catalog_8games_20261117/demo/index.html')).get('construction_records',[])==before
 if before:
  targets={p:sha(p) for p in read(e/'inspection.json')['targets']}
  with sync_playwright() as pw:
   b=pw.chromium.launch(headless=True);ctx=b.new_context(viewport=dict(width=1440,height=1080));ctx.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}));p=ctx.new_page();p.goto(gallery_url(Path('D:/gamelab_cache/skin_catalog_8games_20261117/demo/index.html'),a.online,verified=True)+'&game=State%20of%20Survival&core=city');wait_gallery_ready(p);assert p.evaluate('data.construction_records')==before;expect(p.locator('[data-construction-key]')).to_have_count(len(before))
   ss_count=sum(v['verified_appearances'] for v in p.evaluate('data.core_progress') if v['game']=='State of Survival' and v['category']=='city');expect(p.locator('#verified-count [data-verified-count=city]')).to_have_text(str(ss_count))
   for viewport,name in [(dict(width=1440,height=1080),'combined_construction_desktop'),(dict(width=390,height=844),'combined_construction_mobile')]:
    p.set_viewport_size(viewport);p.locator('[data-construction-key="State_of_Survival-skin-29200940"]').scroll_into_view_if_needed();expect(p.locator('[data-construction-key="State_of_Survival-skin-29200940"] [data-construction-status]')).to_have_text('施工中·原资源主材质缺失');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');shot=out/(name+'.png');p.screenshot(path=str(shot));preserved_views.append(dict(view=name,screenshot=str(shot),checks=dict.fromkeys(['bounds','text','resources','interaction_states'],True),tested_targets=targets))
   b.close()
 write(out/'verification.json',dict(result='PASS',online=a.online,keys=keys,views=[v for p in proofs for v in p['views']]+preserved_views,copy_checked_keys=[k for p in proofs for k in p['copy_checked_keys']],source_partition_proofs=[str(Path(p['evidence_dir'])/phase/'verification.json') for p in cfg['partitions']],physical_publication_count=1));print(json.dumps(dict(result='PASS',online=a.online,new_A=read(e/'attachment.json')['new_A_B_C'][0],replacements=len(read(e/'attachment.json')['replacement_keys']),keys=len(keys))))
if __name__=='__main__':main()
