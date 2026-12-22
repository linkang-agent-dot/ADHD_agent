"""Stage ten source-ready, media-incomplete city records without touching gallery data."""
import json,hashlib,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119')
OUT=ROOT/'美术资产/交付暂存/A主城_20261119/LastWar前10原周期取源';OUT.mkdir(exist_ok=True)
plan=json.loads((OUT/'前10款完整周期取源计划.json').read_text(encoding='utf-8'));cycles=json.loads((OUT/'前10款_原控制器与Timeline周期核查.json').read_text(encoding='utf-8'));byid={r['id']:r for r in cycles['records']};wanted=set(byid)
receipt=None
for p in BASE.glob('root_download_*dependencies.json'):
    d=json.loads(p.read_text(encoding='utf-8'))
    if set(d['ids'])==wanted:receipt=d;shutil.copyfile(p,OUT/'官方CDN_前10依赖_下载凭证.json');break
assert receipt and len(receipt['receipts'])==230 and all(r['accepted'] for r in receipt['receipts'])
mapping=json.loads((BASE/'city_root_dlc_map.json').read_text(encoding='utf-8'));identities={r['id']:r for r in mapping['records']};bybundle={Path(r['path']).name:r for r in receipt['receipts']}
for r in plan['records']:
    ident=identities[r['id']];b=ident['bundles'][0];src=bybundle[b['name']]
    row={'key':ident['key'],'game':'Last War','id':r['id'],'name':r['name'],'has_dynamic':'是','configured_root':r['configured_root'],
        'original_prefab':r['root_path'],'root_source':src['path'],'root_sha256':src['sha256'],'required_dependencies':r,
        'original_controller_timeline_evidence':byid[r['id']],'qualified':False,'gif':None,'gap':'原根和递归依赖齐；完整周期运行/原Shader全局状态未验证，不能交GIF成品',
        'gallery_write_allowed':False,'covers_existing_media':False}
    (OUT/(r['id']+'.json')).write_text(json.dumps(row,ensure_ascii=False,indent=2),encoding='utf-8')
validation={'source_ready_records':10,'dependencies':230,'bytes':sum(r['actual_bytes'] for r in receipt['receipts']),'new_completed_gifs':0,
    'all_http_crc_size_checks_passed':all(r['http']==200 and r['file_crc32']==r['manifest_crc'] and r['actual_bytes']==r['expected_bytes'] for r in receipt['receipts']),
    'complete_cycle_verified':False,'gallery_modified':False}
assert validation['all_http_crc_size_checks_passed']
(OUT/'validation.json').write_text(json.dumps(validation,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(validation,ensure_ascii=False))
