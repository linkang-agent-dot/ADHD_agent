"""Render the stable offline resource hub from the current art research register."""
import json
import base64
import mimetypes
import hashlib
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = Path(r'D:\gamelab_cache\art_inventory_20261117')
BASE = 'https://gamelab.tap4fun.com'


def build():
    full=ROOT/'美术资产/八款游戏皮肤索引.json'
    if full.is_file():return build_full(full)
    source = ROOT/'美术资产/资产索引.json'
    art = json.loads(source.read_text(encoding='utf-8'))
    records = []
    for r in art['records']:
        image = dict(r.get('preview_image') or {})
        if not image and r.get('local_path') and Path(r['local_path']).suffix.lower() in ['.png','.jpg','.webp','.jpeg']:
            image = {'path':r['local_path'],'label':'界面参考图','source_url':r.get('reference_url',r.get('source','')),
                     'binding':'原始参考画面，不代表模型原件已取得'}
        if image:
            path = Path(image['path'])
            assert path.is_file(),path
            image['data_uri']='data:'+mimetypes.guess_type(path.name)[0]+';base64,'+base64.b64encode(path.read_bytes()).decode('ascii')
        keys = list(r.get('resource_keys',{}).values())
        key = r.get('resource_keys',{}).get('module_id') or (keys[0] if keys else '')
        original = r.get('key','').startswith('LAP-UI-')
        status = ('原件已定位' if original else '成品入口' if r.get('main_url') else
                  '参考图已定位' if r.get('local_path') else
                  '源索引已定位' if r.get('bundle_manifest') else '模型入口待定位')
        directory = ('WOS → 游戏包 → art/whiteout_survival-art.tar.gz；索引内查资源名' if r['game']=='WOS' and r['kind']!='节日活动美术' else
                     'Puzzles & Survival → 美术成品 → 3D模型；对应皮肤模型仍待定位' if r['game']=='P&S' and r['kind']!='节日活动美术' else
                     'WOS → 美术成品 → 3D模型 → 建筑场景与道具' if r.get('main_url') else
                     r.get('local_path') or '实机参考图，见来源记录')
        urls=[]
        if r.get('main_url'):
            urls.append({'label':'下载成品','url':r['main_url']})
        if original:
            urls.append({'label':'打开本地原件','url':Path(r['local_path']).as_uri()})
        elif r.get('local_path'):
            urls.append({'label':'查看参考图','url':Path(r['local_path']).as_uri()})
        if r.get('reference_url'):
            urls.append({'label':'原视频出处','url':r['reference_url']})
        if r.get('source','').startswith('https://'):
            urls.append({'label':'来源','url':r['source']})
        name=r['name']
        for token,label in [('halloween2026','万圣节登录特效网格'),('moonfestival2026','中秋登录特效网格'),('thanksgiving2026','感恩节登录特效网格')]:
            if token in name:
                name=label
        records.append({'id':r['key'],'name':name,'game':r['game'],'kind':r['kind'],
                        'status':status,'resource_key':key,'location':directory,
                        'note':r['asset_status'],'version':r['version'],
                        'report':r['report'],'links':urls,'image':image or None})
    archive = json.loads((CACHE/'wos_art_entries.json').read_text(encoding='utf-8'))
    file = next(x for x in archive['items'] if x['name']=='whiteout_survival-art.tar.gz')
    payload = {'updated_at':datetime.fromtimestamp(source.stat().st_mtime).astimezone().strftime('%Y-%m-%d %H:%M:%S'),
               'built_at':datetime.now().astimezone().isoformat(),'records':records,
               'wos_archive':BASE+file['url'],
               'catalogs':[{'game':game,'count':next(c['listed'] for c in art['catalog_coverage'] if c['scope']==scope),
                            'scope':label,'path':path} for game,scope,label,path in [
                            ('WOS','WOS全部3D成品目录','3D成品目录','WOS → 美术成品 → 3D模型'),
                            ('P&S','P&S全部3D成品目录','3D成品目录','Puzzles & Survival → 美术成品 → 3D模型'),
                            ('Last War','Last War建筑类3D成品目录','已查建筑类','Last War → 美术成品 → 3D模型 → 建筑')]]}
    # No external images, fonts or scripts: the page remains a single offline file.
    template = Path(__file__).with_name('resource_hub.html.template').read_text(encoding='utf-8')
    encoded = json.dumps(payload,ensure_ascii=False).replace('<','\\u003c').replace('&','\\u0026')
    page = template.replace('__RESOURCE_DATA__',encoded)
    assert '__RESOURCE_DATA__' not in page
    out = ROOT/'美术资产/资源与下载入口.html'
    staged = out.with_suffix('.html.building')
    staged.write_text(page,encoding='utf-8')
    staged.replace(out)
    print(json.dumps({'html':str(out),'records':len(records),'bytes':out.stat().st_size,'auto_refresh_seconds':30},ensure_ascii=False))
    return out


def build_full(source):
    from gallery_external_media import MediaStore
    media_store=MediaStore()
    art=json.loads(source.read_text(encoding='utf-8'))
    audit_path=ROOT/'美术资产/LA_主城动态组件证据_20261119.json'
    dynamics={}
    review_path=ROOT/'美术资产/封面审查_需还原条目_20261119.json'
    cover_reviews=json.loads(review_path.read_text(encoding='utf-8')) if review_path.is_file() else {}
    if audit_path.is_file():
        audit=json.loads(audit_path.read_text(encoding='utf-8'))
        dynamics={r['key']:{k:row[k] for k in ['has_dynamic','asset_path','bundle','version','source_sha256','dynamic_evidence','scope']} for row in audit['rows'] for r in row['records']}
    core_audit_path=ROOT/'美术资产/核心三类_has_dynamic_缓存扫描_20261119.json'
    if core_audit_path.is_file():
        core_audit=json.loads(core_audit_path.read_text(encoding='utf-8'))
        current={r['key']:r for r in art['records']}
        for row in core_audit['records']:
            record=current[row['key']]
            assert record['version']==row['version'] and record.get('resource_keys',{})==row['resource_keys'],row['key']
            prior=dynamics.get(row['key'],{})
            audit_source=row['dynamic_audit'].get('source') or next((e.get('source') for e in row['dynamic_evidence'] if e.get('source')), {})
            dynamics[row['key']]={**prior,'has_dynamic':row['has_dynamic'],'dynamic_evidence':row['dynamic_evidence'],'negative_evidence':row.get('negative_evidence',[]),'version':row['version'],
                                  'asset_path':prior.get('asset_path') or row['resource_keys'].get('model_world') or row['resource_keys'].get('model') or '原world来源未取到',
                                  'source_sha256':audit_source.get('sha256',''),'scope':row['dynamic_audit'].get('scope') or '本地原world组件/序列正证据；依赖未全审，未确定不等于静态。'}
            if row['dynamic_audit'].get('asset_path'):dynamics[row['key']]['asset_path']=row['dynamic_audit']['asset_path']
            for field in ['city_source_packet_reviews','city_source_packet_conflicts']:
                if row.get(field):dynamics[row['key']][field]=row[field]
    records=[];pool={};paths={}
    for r in art['records']+art.get('special_sets',[]):
        picture=dict(r.get('preview_image') or {})
        if not picture and r.get('local_path') and Path(r['local_path']).suffix.lower() in ['.png','.jpg','.jpeg','.webp']:
            picture={'path':r['local_path'],'label':'界面参考图','source_url':r.get('reference_url',''),'binding':'原始参考画面'}
        image=None
        if picture:
            path=Path(picture['path'])
            assert path.is_file(),path
            if str(path) not in paths:
                ref,media_meta=media_store.add(path,r['key'])
                paths[str(path)]=ref
                pool[ref]=media_meta
            image={k:v for k,v in picture.items() if k in ['label','source_url','width','height','binding','frames','problems','description','quality_warning','display_note']}
            image['ref']=paths[str(path)]
        additional=[]
        for extra in r.get('additional_preview_media',[]):
            path=Path(extra['path']);assert path.is_file(),path
            ref,media_meta=media_store.add(path,r['key'],extra['sha256'],extra['mime'])
            if ref not in pool:
                pool[ref]=media_meta
            additional.append({k:v for k,v in extra.items() if k!='path'}|{'ref':ref})
        excerpt=r.get('approved_cover_excerpt') or {}
        excerpt_approved=bool(excerpt and excerpt.get('approved') is True and excerpt.get('wholecycle') is False and excerpt.get('complete_original_cycle_approved') is False and excerpt.get('speed_multiplier')==1.0 and excerpt.get('authority'))
        client=dict(r.get('original_client_presentation') or {})
        if client:
            video=Path(client.pop('video_path'));assert video.is_file()
            _,video_meta=media_store.add(video,r['key'],client.get('video_sha256'),'video/mp4')
            client['url']=video_meta['url']
        assets=r.get('model_assets',[])
        keys=[v for v in r.get('resource_keys',{}).values() if v]
        preview_model=picture.get('source_model') if picture.get('binding_role') in ['actual_model_thumbnail','actual_model_motion'] else None
        if preview_model:
            assert preview_model in keys and any(a['name']==preview_model for a in assets),(r['key'],preview_model)
        if picture.get('binding_role')=='original_world_motion':
            proof=picture['original_world_proof'];preview_model=picture['source_model']
            assert proof['schema']=='original_world_motion_proof_v1'
            assert proof['source_key']==r['key'] and proof['project']==r['project']
            assert proof['source_model']==preview_model and preview_model in keys
            assert proof['original_resource_keys']==r['resource_keys']
            assert isinstance(proof['root_id'],str) and proof['source_prefab']['sha256']
        if picture.get('binding_role')=='original_world_sprite':
            assert picture['world_sprite']['name'] in keys and isinstance(picture['world_sprite']['path_id'],str)
        explicit_world_resource=None
        if picture.get('binding_role')=='original_world_static_texture':
            proof=r['original_world_static_binding'];explicit_world_resource=proof['configured_root']
            assert proof['version']==r['version'] and proof['resource_keys']==r['resource_keys']
            assert r['resource_keys'][proof['configured_field']]==explicit_world_resource
            assert proof['source']['sha256'] and isinstance(proof['root_path_id'],str)
        project=r.get('project','')
        status='模型成品已定位' if assets else '源索引已定位' if keys else '模型入口待定位'
        if r.get('special_type')=='定制外显':status='实际外观待补'
        if r['kind']=='外显套装':status='套装成员已对应'
        if r['kind']=='主城特效':status='效果 GIF · 导出有报错' if picture.get('problems') else '效果 GIF 已定位' if image else '实际效果待补'
        if r.get('classification_review',{}).get('currently_low_resolution_reference'):status='低清参考·待原资源替换'
        if r.get('source_level')=='原客户端实拍 MP4':status='原客户端实拍 MP4'
        links=[]
        links.extend(r.get('native_resource_links',[]))
        if assets:
            a=assets[0]
            location=r['game']+' → 美术成品 → 3D模型 → '+' / '.join(a.get('group',[]))+' → '+a['name']
            for a in assets[:3]:
                url=a.get('main_url') or a['url']
                links.append({'label':'模型文件：'+a['name'],'url':BASE+url if url.startswith('/') else url})
        elif project:
            location=r['game']+' → 游戏包；按下方资源名查找。独立模型入口待定位。'
        else:
            location=r.get('asset_status','原活动参考资料')
            if r.get('main_url'):links.append({'label':'下载成品','url':r['main_url']})
        if picture.get('download_url'):
            location=r['game']+' → 美术成品 → 特效；按下方资源名查找，原始资源包可直接下载。'
            links.append({'label':'下载特效原始资源包','url':picture['download_url']})
        if picture.get('image_url'):
            links.append({'label':'原始图像文件','url':picture['image_url']})
        for key,label in [('reference_url','原视频出处')]:
            if r.get(key):links.append({'label':label,'url':r[key]})
        records.append({'id':r['key'],'name':r['name'],'game':r['game'],'kind':r['kind'],'project':project,
                        'status':status,'resource_key':explicit_world_resource or r.get('native_resource_key') or preview_model or (keys[0] if keys else r.get('icon_key','')),'native_animation':r.get('native_animation',''),
                        'preview_model_key':preview_model,
                        'location':location,'note':r['asset_status'],'version':r['version'],'links':links,'image':image,
                        'is_default':r.get('is_default',False),
                        'default_reference_only':r.get('default_reference_only',False),
                        'default_acquisition':r.get('default_acquisition',False),
                        'acquisition_classification':r.get('acquisition_classification'),
                        'original_world_proof':r.get('original_world_proof'),
                        'classification_review':r.get('classification_review'),
                        'classification_before_review':r.get('classification_before_review'),
                        'cover_replacement_proof':r.get('cover_replacement_proof'),
                        'city_world_sprite_binding':r.get('city_world_sprite_binding'),
                        'original_world_static_binding':r.get('original_world_static_binding'),
                        'native_bundle_files':r.get('native_bundle_files',[]),
                        'original_client_preview':client or None,
                        'original_client_still':r.get('original_client_still'),
                        'additional_preview_media':additional,
                        'approved_cover_excerpt':excerpt if excerpt_approved else None,
                        'reference_only':bool(image and (cover_reviews.get(r['key'],{}).get('reference_only') or (r['kind'] in ['主城外观','行军外观','行军特效','行军拖尾'] and (r.get('source_level') in ['原客户端实拍 MP4','原客户端截图'] or picture.get('label')=='实机参考图' or r['name']=='制作中')))),
                        'cover_review':cover_reviews.get(r['key']),
                        'dynamic_review':dynamics.get(r['key']) or r.get('dynamic_review'),
                        'has_dynamic':(dynamics.get(r['key']) or r.get('dynamic_review') or {}).get('has_dynamic'),
                        'dynamic_evidence':(dynamics.get(r['key']) or r.get('dynamic_review') or {}).get('dynamic_evidence',[]),
                        'negative_evidence':(dynamics.get(r['key']) or r.get('dynamic_review') or {}).get('negative_evidence',[]),
                        'march_motion_review':r.get('march_motion_review'),
                        'static_preview_review':r.get('static_preview_review'),
                        'appearance_alias_of':r.get('appearance_alias_of'),
                        'appearance_alias_review':r.get('appearance_alias_review'),
                        **{k:r.get(k,[] if k in ['themes','members','milestones','source_rows','sets','acquisition_evidence'] else '') for k in ['themes','theme_basis','members','milestones','source_rows','sets','special_type','set_flags','acquisition_evidence','public_acquisition','public_duration','source_level']}})
    # Put resources that can be seen first; all records remain searchable.
    for record in records:
        if record['approved_cover_excerpt']:
            record['reference_only']=False
            record['prior_cover_review']=record['cover_review']
            record['cover_review']=None
    from appearance_source_status import attach_notes
    attach_notes(records)
    from core_appearance_scope import CORE_CATEGORIES, SOURCE_KINDS, SCOPE_NOTE, category, progress
    for record in records:record['core_category']=category(record)
    records.sort(key=lambda r:(not bool(r['image']),r['game'],r['kind'],r['name']))
    archive=json.loads((CACHE/'wos_art_entries.json').read_text(encoding='utf-8'))
    file=next(x for x in archive['items'] if x['name']=='whiteout_survival-art.tar.gz')
    payload={'updated_at':datetime.fromtimestamp(source.stat().st_mtime).astimezone().strftime('%Y-%m-%d %H:%M:%S'),
             'built_at':datetime.now().astimezone().isoformat(),'records':records,'image_pool':pool,
             'core_categories':CORE_CATEGORIES,'core_kind_mapping':SOURCE_KINDS,'core_progress':progress(records),'core_scope_note':SCOPE_NOTE,
             'wos_archive':BASE+file['url'],'coverage':art['coverage'],
             'catalogs':[{'game':g['game'],'count':g['records'],'scope':'外观资源条目','path':g['game']+' → 美术成品 / 游戏包',
                          'city':g['kinds'].get('主城外观',0),'march':g['kinds'].get('行军外观',0),'images':g['images']} for g in art['coverage']]}
    from construction_status_reviews import attach_payload
    attach_payload(payload)
    template=Path(__file__).with_name('appearance_gallery.html.template').read_text(encoding='utf-8')
    # Explicit user exception applies only to this gallery, not other HTML reports.
    # Every image and MP4 is a hash-versioned same-site file; HTML is metadata only.
    # Rich component trees are repeated in audit metadata (~100MB). Retain every
    # field in per-key provenance JSON, hydrate on detail open, never drop proof.
    from gallery_metadata_shards import shard_payload
    payload=shard_payload(payload,media_store)
    media_manifest=media_store.write_manifest()
    payload['media_delivery']={'mode':'external_lazy','manifest':'media-manifest.json','scope':'gamelab-skin-library_c201 only'}
    payload['media_delivery'].update(routes=media_manifest.get('volume_routes',{}),volumes=media_manifest.get('volumes',[]))
    encoded=json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('&','\\u0026')
    page=template.replace('__RESOURCE_DATA__',encoded).replace('__EMBEDDED_IMAGES__','').replace('__KB_URL__',BASE)
    out=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\八款游戏_皮肤资源.html')
    staged=out.with_suffix('.html.building');staged.write_text(page,encoding='utf-8');staged.replace(out)
    # Keep the established entry; media directories accompany the local gallery.
    link=out.as_uri()
    entry='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta http-equiv="refresh" content="0;url='+link+'"><title>八款游戏皮肤资源</title><p><a href="'+link+'">打开八款游戏完整皮肤资源目录</a></p></html>'
    (ROOT/'美术资产/资源与下载入口.html').write_text(entry,encoding='utf-8')
    print(json.dumps({'html':str(out),'records':len(records),'images':sum(bool(r['image']) for r in records),'unique_images':len(pool),'bytes':out.stat().st_size,'external_files':media_manifest['count'],'external_bytes':media_manifest['total_bytes']},ensure_ascii=False))
    return out


if __name__=='__main__':
    build()
