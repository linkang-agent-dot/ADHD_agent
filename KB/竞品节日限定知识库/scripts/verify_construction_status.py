"""Check exact suspended IDs, exclusion, state-proof download and mobile grouping."""
import argparse,json,subprocess,sys,traceback
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from verified_gallery_filter import read,write,S,T,payload
from gallery_external_media import sha
from gallery_test_support import gallery_url,wait_gallery_ready
from construction_status_reviews import excluded_ids
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--online',action='store_true');ap.add_argument('--output-dir',type=Path);ap.add_argument('--expected-A',type=int);ap.add_argument('--contact-name');a=ap.parse_args();e=a.evidence_dir;phase='online' if a.online else 'local';out=a.output_dir or e/phase;out.mkdir(parents=True,exist_ok=True);base=out/'verified-filter';base.mkdir(exist_ok=True)
 result=dict(result='FAIL',online=a.online,views=[])
 try:
  args=[sys.executable,'-X','utf8',str(S/'verify_verified_gallery_filter.py'),'--evidence-dir',str(e),'--output-dir',str(base)]+(['--online'] if a.online else []);r=subprocess.run(args,capture_output=True,encoding='utf-8',errors='replace');(out/'verified.log').write_text(r.stdout+r.stderr,encoding='utf-8');assert r.returncode==0,r.stdout+r.stderr;result=read(base/'verification.json');result['result']='FAIL'
  d=payload();items=d['construction_records'];cfg=read(e/'interface-batch.json');keys=[r['key'] for r in items];assert len(keys)==cfg['expected_construction_count'] and set(keys)==set(cfg['expected_construction_keys']);approved_excluded,pending_excluded=excluded_ids();excluded=['State_of_Survival-skin-'+i for i in approved_excluded+pending_excluded];assert not set(excluded)&set(keys)
  targets={p:sha(p) for p in read(e/'inspection.json')['targets']};bykey={v['key']:v for v in items}
  with sync_playwright() as pw:
   b=pw.chromium.launch(headless=True);ctx=b.new_context(viewport=dict(width=1440,height=1080),accept_downloads=True);ctx.route('https://demo.tap4fun.com/demo-auth/verify',lambda r:r.fulfill(json={'loggedIn':True}));p=ctx.new_page();errors=[];p.on('pageerror',lambda x:errors.append(str(x)));url=gallery_url(T,a.online,verified=True)+'&game=State%20of%20Survival&core=city';p.goto(url);wait_gallery_ready(p)
   def check():
    assert p.locator('[data-construction-key]').evaluate_all('(ns)=>ns.map(n=>n.dataset.constructionKey)')==keys
    for key in keys:
     row=p.locator('[data-construction-key="'+key+'"]');expect(row).to_contain_text(bykey[key]['display_status']);expect(row).to_contain_text(bykey[key]['reason']);expect(row).to_contain_text(key.rsplit('-',1)[-1]);expect(p.locator('.card[data-resource="'+key+'"]')).to_have_count(0)
    expect(p.locator('#construction-section img,#construction-section video')).to_have_count(0);expect(p.locator('[data-construction-key="State_of_Survival-skin-29200940"] [data-construction-status]')).to_have_text('施工中·原资源主材质缺失');expect(p.locator('#verified-count [data-verified-count="city"]')).to_have_text(str(result['accepted_appearances_by_game']['State of Survival']['city']) if p.locator('#game').input_value() else str(result['accepted_appearance_totals']['city']))
    assert all(p.locator('[data-construction-key="'+key+'"]').count()==0 for key in excluded)
   def shot(name):
    assert not errors and p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');path=out/(name+'.png');p.screenshot(path=str(path));result['views'].append(dict(view=name,screenshot=str(path),checks=dict.fromkeys(['bounds','text','resources','interaction_states'],True),tested_targets=targets))
   check();p.locator('[data-construction-key]').first.scroll_into_view_if_needed();shot('construction_items_desktop');
   for id in cfg.get('new_construction_ids',[]):
    key='State_of_Survival-skin-'+id;target=p.locator('[data-construction-key="'+key+'"]');expect(target.locator('[data-construction-status]')).to_have_text(bykey[key]['display_status']);target.scroll_into_view_if_needed();shot('construction_new_'+id)
   p.locator('[data-construction-key="State_of_Survival-skin-29200940"]').scroll_into_view_if_needed();shot('construction_940_label')
   download_key='State_of_Survival-skin-'+(cfg.get('new_construction_ids') or ['29200940'])[-1]
   with p.expect_download() as event:p.locator('[data-construction-proof="'+download_key+'"]').click()
   proof=read(Path(event.value.path()));assert proof==bykey[download_key];shot('construction_status_download')
   p.set_viewport_size(dict(width=390,height=844));check();p.locator('[data-construction-key="State_of_Survival-skin-29200940"]').scroll_into_view_if_needed();shot('construction_items_mobile')
   for id in cfg.get('new_construction_ids',[]):
    p.locator('[data-construction-key="State_of_Survival-skin-'+id+'"]').scroll_into_view_if_needed();shot('construction_new_mobile_'+id)
   p.locator('#game').select_option('Last War');wait_gallery_ready(p);expect(p.locator('[data-construction-key]')).to_have_count(0);shot('construction_items_exclusion');p.locator('#game').select_option('');p.locator('#core-categories [data-core="all"]').click();wait_gallery_ready(p);check();shot('construction_items_all_games')
   p.locator('#verified-only').uncheck();wait_gallery_ready(p);expect(p.locator('#construction-section')).to_be_hidden();b.close()
  assert all(sha(p)==h for p,h in targets.items());result.update(result='PASS',construction_keys=keys,excluded_ids=approved_excluded,excluded_pending_ids=pending_excluded,construction_mapping_sha256=sha(e/'inputs/mapping.json'),new_media=0,new_approvals=0)
 except Exception as ex:result.update(result='FAIL',error=str(ex),traceback=traceback.format_exc())
 write(out/'verification.json',result);print(json.dumps({k:result[k] for k in ['result','online','error'] if k in result},ensure_ascii=False));return 0 if result['result']=='PASS' else 1
if __name__=='__main__':raise SystemExit(main())
