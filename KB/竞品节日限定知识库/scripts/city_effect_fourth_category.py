"""Audit the existing city-effect records, inspect the UI, then project D without new media."""
import argparse,copy,json,re,subprocess,sys
from collections import Counter
from pathlib import Path
from playwright.sync_api import sync_playwright
from gallery_external_media import sha,MediaStore,checked_media_path
from gallery_media_volumes import read,write
from gallery_test_support import gallery_url,wait_gallery_ready
S=Path(__file__).resolve().parent;R=S.parent;A=R/'美术资产';C=Path('D:/gamelab_cache/skin_catalog_8games_20261117');T=C/'demo/index.html'
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--phase',choices=['inspect','build'],required=True);a=ap.parse_args();e=a.evidence_dir
    if a.phase=='inspect':
        catalog=read(A/'八款游戏皮肤索引.json');rows=[r for r in catalog['records'] if r['kind']=='主城特效'];assert len(rows)==36
        audited=[]
        for r in rows:
            p=r.get('original_client_presentation') or {};image=r.get('preview_image') or {};default=bool(r.get('is_default') or r['name']=='无特效')
            audited.append(dict(key=r['key'],game=r['game'],name=r['name'],source_level=r.get('source_level'),source_path=r.get('source'),empty_or_default=default,
                image_reference=bool(image),client_reference=bool(p),client_reviewed=p.get('reviewed',False),client_accepted_flag=p.get('accepted'),client_video_sha256=p.get('video_sha256'),
                source_qualified=False,reason='已验实拍参考，未获资源GIF成品资格' if p else '默认/无特效项，不作为补图目标' if default else '公开低清参考，待原资源' if r.get('source_level')=='公开图鉴参考' else '尚无已验动态成品'))
        write(e/'主城特效_核查清单.json',dict(result='AUDITED',records=audited,qualified_before=0,raw_counts=dict(Counter(r['game'] for r in rows)),client_review_note='LA六款在已验实拍清单中，但现行36段只作附加参考，不计合格资源GIF；2005 accepted字段未取到，reviewed=true保留，不推断补true。'))
        tool='C:/ADHD_agent/KB/方法论/tools/gui_sop.py';subprocess.run([sys.executable,'-X','utf8',tool,'begin','--session-id','01a1ef08-691e-78f2-a20e-5c4421016f27','--manifest',str(e/'gui-evidence.json'),'--name','D主城特效并列入口与缺口核查','--view','d_desktop','--view','d_mobile','--view','d_construction','--view','d_client_reference','--view','d_login'],check=True)
        immutable=[A/'八款游戏皮肤索引.json',C/'native_appearance_overlays.json',A/'核心三类_has_dynamic_缓存扫描_20261119.json',C/'appearance_classification_reviews.json']
        payload=json.loads(re.search(r'id="resource-data">(.*?)</script>',T.read_text(encoding='utf-8'),re.S).group(1))
        write(e/'before.json',dict(immutable_files={str(p):sha(p) for p in immutable},progress=payload['core_progress'],page_sha256=sha(T)))
        write(e/'inputs/media-manifest-before.json',read(T.parent/'media-manifest.json'))
        for p in [T,C/'八款游戏_皮肤资源.html',S/'appearance_gallery.html.template',S/'core_appearance_scope.py']:(e/'inputs'/('before-'+p.name)).write_bytes(p.read_bytes())
        targets=[*immutable,T,C/'八款游戏_皮肤资源.html',T.parent/'media-manifest.json',S/'appearance_gallery.html.template',S/'core_appearance_scope.py',Path(__file__).resolve()];nodes=[]
        with sync_playwright() as pw:
            b=pw.chromium.launch(headless=True);ctx=b.new_context(viewport=dict(width=1440,height=1080));ctx.route('https://demo.tap4fun.com/demo-auth/verify',lambda t:t.fulfill(json=dict(loggedIn=True)));p=ctx.new_page();p.goto(gallery_url(T,verified=True));wait_gallery_ready(p)
            p.locator('#game').select_option('Last Asylum');p.locator('#kind').select_option('主城特效');wait_gallery_ready(p)
            observed=dict(core=p.evaluate('state.core'),verified=p.evaluate('state.verified'),cards=p.locator('.card').count(),type='主城特效');assert observed==dict(core='archive',verified=True,cards=0,type='主城特效')
            write(e/'before-visible.json',observed);p.screenshot(path=str(e/'before-hidden-city-effects.png'))
            for sel in ['#core-categories','#core-progress','#verified-count','#gallery','#construction-section']:
                box=p.locator(sel).evaluate('(n)=>({tag:n.tagName,parent:n.parentElement.tagName,display:getComputedStyle(n).display,width:n.getBoundingClientRect().width,overflow:getComputedStyle(n).overflow})');nodes.append(dict(path=sel,parent_chain=['html','body','main',sel],layout_owner='Existing responsive wrapping core navigation and statistics',layout=box,binding_review='Add independent city_fx core, preserve ABC acceptance and original-client reference distinction.'))
            b.close()
        write(e/'inspection.json',dict(references=[str(A/'外显预览_审查合格标准.md'),str(e/'主城特效_核查清单.json'),str(e/'before-visible.json')],targets=list(map(str,targets)),nodes=nodes))
        p=e/'gui-evidence.json';g=read(p);g['inspection']=str(e/'inspection.json');write(p,g)
        write(e/'interface-batch.json',dict(title='D主城特效入口',construction_groups=True,expected_batches_before=2,full_regression=True))
        # Publisher only needs these fields; this is an interface batch, not a new media approval.
        write(e/'batch.json',dict(title='D主城特效入口',ids=[],upload_archive_path='E:/KB_归档/竞品图库_已上传tar_20261120/d-cityfx-volume-root-20261120.tar.gz'))
        print(json.dumps(dict(result='INSPECTED',raw=36,qualified=0,LA_client_references=6)));return
    from core_appearance_scope import CORE_CATEGORIES,SOURCE_KINDS,SCOPE_NOTE,progress
    before=read(e/'before.json');assert all(sha(p)==h for p,h in before['immutable_files'].items())
    text=T.read_text(encoding='utf-8');data=json.loads(re.search(r'id="resource-data">(.*?)</script>',text,re.S).group(1));old_progress=data['core_progress'];manifest=read(T.parent/'media-manifest.json');store=MediaStore();store.rows={r['sha256']:copy.deepcopy(r) for r in manifest['files']};changed=[]
    for stub in data['records']:
        if stub['kind']!='主城特效':continue
        changed.append(stub['id']);stub['core_category']='city_fx'
        for kind in ['detail','card']:
            if kind+'_data_url' not in stub:continue
            old=checked_media_path(T.parent,stub[kind+'_data_url']);assert sha(old)==stub[kind+'_data_sha256'];record=read(old);record['record']['core_category']='city_fx'
            new=store.metadata(kind+'_'+stub['id'],record);stub[kind+'_data_url']=new['url'];stub[kind+'_data_sha256']=new['sha256']
    assert len(changed)==36
    new_progress=progress(read(A/'八款游戏皮肤索引.json')['records']);normalize=lambda rows:[{**r,'verified_ids':sorted(r['verified_ids'])} for r in rows]
    assert normalize([row for row in new_progress if row['category']!='city_fx'])==normalize(old_progress)
    old_rows={(r['game'],r['category']):r for r in old_progress}
    new_progress=[old_rows.get((r['game'],r['category']),r) for r in new_progress]
    data.update(core_categories=CORE_CATEGORIES,core_kind_mapping=SOURCE_KINDS,core_scope_note=SCOPE_NOTE,core_progress=new_progress)
    assert [row for row in data['core_progress'] if row['category']!='city_fx']==old_progress
    export=store.metadata('source_index',dict(schema='gallery_source_index_v2',updated_at=data['updated_at'],records=data['records'],core_progress=data['core_progress']));data['metadata_delivery']['index_download']=export
    after=store.write_manifest();data['media_delivery'].update(routes=after['volume_routes'],volumes=after['volumes'])
    assert {r['sha256']:r for r in manifest['files'] if r['mime']!='application/json'}=={r['sha256']:r for r in after['files'] if r['mime']!='application/json'}
    encoded=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('&','\\u0026');template=(S/'appearance_gallery.html.template').read_text(encoding='utf-8');source=template.replace('__RESOURCE_DATA__',encoded).replace('__EMBEDDED_IMAGES__','').replace('__KB_URL__','https://gamelab.tap4fun.com');(C/'八款游戏_皮肤资源.html').write_text(source,encoding='utf-8',newline='')
    # Keep the already-authorized login gate and update only its payload and template.
    subprocess.run([sys.executable,'-X','utf8',str(S/'prepare_skin_demo.py')],check=True)
    assert all(sha(p)==h for p,h in before['immutable_files'].items())
    write(e/'build.json',dict(result='PASS',changed_category_records=changed,new_binary_media=0,ABC_progress_unchanged=True,page_sha256=sha(T)))
    print('PASS D projection; original catalogue/overlays/ABC/media unchanged')
if __name__=='__main__':main()
