"""Check an approved static delivery against an unchanged, accepted publication.

Writes only an audit receipt. Does not attach, rebuild, publish or run browsers.
"""
import argparse,base64,hashlib,json
from datetime import datetime
from pathlib import Path
from core_appearance_scope import category,compliant,verified_motion
from verify_approved_delta4_gallery import script_blocks
ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产';CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
ap=argparse.ArgumentParser(__doc__);ap.add_argument('--manifest',type=Path,required=True);ap.add_argument('--game',required=True);ap.add_argument('--expected-count',type=int,required=True);ap.add_argument('--authority',required=True);ap.add_argument('--publication',type=Path,default=ART/'已批增量4_线上交付_20261119.json');ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
delivery=load(a.manifest);selected=[r for r in delivery['records'] if r['game']==a.game];assert len(selected)==a.expected_count
index={r['key']:r for r in load(ART/'八款游戏皮肤索引.json')['records']}
publication=load(a.publication);page=CACHE/'demo/index.html';digest=sha(page);assert publication['published'] and digest==publication['page_sha256']
payload=json.loads(next(raw for ident,raw in script_blocks(page,{'resource-data'})));web={r['id']:r for r in payload['records']}
refs=set();rows=[]
for source in selected:
    key=source['key'];r=index[key];front=web[key];image=r['preview_image'];expected=source['media_sha256']
    assert r['game']==front['game']==a.game and r['name']==front['name']==source['name']
    assert category(r)=='city' and front['core_category']=='city'
    assert source['has_dynamic']==front['has_dynamic']==r['dynamic_review']['has_dynamic']=='否'
    assert not front['dynamic_evidence'] and front['negative_evidence']
    assert r['static_preview_review']['approved'] and front['static_preview_review']['approved']
    assert compliant(r) and not verified_motion(r) and not front['reference_only']
    assert Path(source['media']).suffix.lower()==Path(image['path']).suffix.lower()=='.png'
    assert sha(source['media'])==sha(image['path'])==expected==front['image']['ref']
    assert image['binding_role']=='original_world_sprite'
    refs.add(expected);rows.append({'key':key,'name':r['name'],'sha256':expected,'has_dynamic':'否','static_approved':True,'binding_role':image['binding_role'],'source_media':source['media'],'published_preview':image['path']})
assert len({r['key'] for r in rows})==a.expected_count
tags={payload['image_pool'][ref]['embedded_id']:ref for ref in refs};seen=set()
for ident,raw in script_blocks(page,set(tags)):
    uri=json.loads(raw)['data_uri'];assert uri.startswith('data:image/png;')
    assert hashlib.sha256(base64.b64decode(uri.split(',',1)[1],validate=True)).hexdigest()==tags[ident];seen.add(ident)
assert seen==set(tags)
for path in publication['proofs']:
    p=load(path);assert p['result']=='PASS' and all(v['tested_targets'][str(page)]==digest for v in p['views'])
assert load(publication['finish_check'])['passed'] and load(publication['complete_output'])['passed']
ledger=load(publication['gui_evidence']);assert all(sha(p)==value for p,value in ledger['targets'].items())
result={'at':datetime.now().astimezone().isoformat(),'result':'PASS','operation':'already_published_no_mutation','authority':a.authority,'game':a.game,'static_approved_count':len(rows),'new_static_added':0,'manifest':str(a.manifest),'manifest_sha256':sha(a.manifest),'page_sha256':digest,'url':publication['url'],'existing_local_online_GUI_proof':str(a.publication),'proofs':publication['proofs'],'gui_evidence':publication['gui_evidence'],'embedded_original_pngs_verified':len(tags),'other_games_in_manifest_ignored':[g for g in sorted({r['game'] for r in delivery['records']}) if g!=a.game],'source_media_or_web_modified':False,'rows':rows}
a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':'PASS','receipt':str(a.out),'game':a.game,'static_count':len(rows),'new_static_added':0,'other_games_not_attached':result['other_games_in_manifest_ignored']},ensure_ascii=False))
