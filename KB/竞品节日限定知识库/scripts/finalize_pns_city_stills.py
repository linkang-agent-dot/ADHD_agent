"""Record this batch's visual review and package only accepted original city stills."""
import hashlib,json,zipfile
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'美术资产/主城皮肤_批次_20261119/P&S'
raw=OUT/'batch.json';data=json.loads(raw.read_text(encoding='utf-8'))
assert data['stats']=={'未确定':1,'否':62,'是':29}
sheets=[OUT/'接触表'/f'原尺寸_{i:02}.png' for i in range(1,7)]
assert all(p.is_file() for p in sheets)
reviewed=[]
for r in data['records']:
    if not r.get('image'):continue
    p=Path(r['image']);assert hashlib.sha256(p.read_bytes()).hexdigest()==r['image_sha256']
    approved=r['id']!='1059'
    review=r['static_preview_review']
    review.update(approved=approved,reviewed_at=datetime.now().astimezone().isoformat(),
        reviewer='主城Codex②',status='执行窗口目视通过，待图库owner接库' if approved else 'G6待修：右侧紫色碎片',
        review_method='全部62款以原始像素尺寸RGBA铺深色底逐张审看；1002/1059/1095另核原尺寸白色/深色双底。',
        contact_sheet=str(sheets[len(reviewed)//12]),
        criteria=['主体完整可辨','世界地图等距斜俯视','名称与原Sprite精确绑定','透明底且保留原阴影'],
        original_transparency_warning='透明PNG直接view_image会暴露隐藏RGB；只能以合成结果判缺损。')
    reviewed.append(r)
data.update(status='61款静图执行窗口审过；1059待修；29款动态待GIF；默认款待等级资源',
            delivery_stats={'static_exported':62,'static_review_pass':61,'static_review_fail':1,'dynamic_yes':29,'unresolved':1},
            contact_sheets=list(map(str,sheets)),source_batch_sha256=hashlib.sha256(raw.read_bytes()).hexdigest())
final=OUT/'batch_reviewed.json';final.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
bundle=OUT/'P&S_主城静图_已验61款.zip'
with zipfile.ZipFile(bundle,'w',compression=zipfile.ZIP_DEFLATED) as z:
    for r in reviewed:
        if r['static_preview_review']['approved']:z.write(r['image'],'静图/'+Path(r['image']).name)
    z.write(final,'batch_reviewed.json')
    for p in sheets:z.write(p,'审查接触表/'+p.name)
with zipfile.ZipFile(bundle) as z:
    assert z.testzip() is None
    assert sum(n.startswith('静图/') and n.endswith('.png') for n in z.namelist())==61
    assert not any(n.startswith('静图/1059_') for n in z.namelist())
proof={'at':datetime.now().astimezone().isoformat(),'reviewed_manifest':str(final),
       'reviewed_manifest_sha256':hashlib.sha256(final.read_bytes()).hexdigest(),
       'zip':str(bundle),'zip_sha256':hashlib.sha256(bundle.read_bytes()).hexdigest(),
       'zip_bytes':bundle.stat().st_size,'pngs_verified':61,'original_byte_matches':62,
       'archive_integrity':'PASS','gallery_published':False,'new_gif_count':0,'new_device_captures':0}
(OUT/'validation.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(proof,ensure_ascii=False))
