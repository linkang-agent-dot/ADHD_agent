"""Apply reviewed product taxonomy after media enrichment, without rebinding assets."""
import copy,json,re
from pathlib import Path
from gallery_external_media import sha
LABEL='低清参考·待原资源替换'
FAMILY=re.compile(r'^(?:Frost Sphere(?: [IVXLCDM]+)?|寒霜星球[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩ]+)$',re.I)
def attach(records,cache):
    path=cache/'appearance_classification_reviews.json'
    if not path.exists():return
    data=json.loads(path.read_text(encoding='utf-8'));reviews={r['key']:r for r in data['records']};by_key={r['key']:r for r in records}
    for r in records:
        if r['game']=='WOS' and FAMILY.fullmatch(r['name']):assert r['key'] in reviews,'New Frost family entry requires taxonomy review'
    for key,review in reviews.items():
        r=by_key[key]
        assert r['name']==review['name'] and r['version']==review['expected_version'] and r['resource_keys']==review['resource_keys']
        assert r['kind'] in [review['from_kind'],review['to_kind']]
        r['classification_before_review']={'kind':r['kind'],'classification':r.get('classification',''),'asset_status':r.get('asset_status','')}
        r['kind']=review['to_kind'];r['classification_review']=copy.deepcopy(review)
        r['classification']='用户确认独立城上光球/光环；主城特效不计A主城皮肤或C行军特效。'+review['reason']
        picture=copy.deepcopy(r.get('preview_image'))
        low=bool(review['low_resolution_reference'] and r.get('source_level')=='公开图鉴参考')
        r['classification_review']['currently_low_resolution_reference']=low
        if low:
            assert picture and sha(picture['path'])==review['image_sha256']
            picture['quality_warning']=LABEL
            picture['description']=LABEL+'；公开图鉴128×128原图，未与本包实体ID独立绑定，不计合格原资源展示。'
            r['preview_image']=picture;r['asset_status']=picture['description']
        elif not picture:r['asset_status']='原表同系列独立主城特效；实际原资源预览未取到，不以图标补齐。'

