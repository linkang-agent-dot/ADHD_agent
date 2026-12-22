"""Fresh ten-root check plus official cached patch scope; never infer static from empty input."""
import json,hashlib,re,sys
from pathlib import Path
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from collect_eight_game_assets import get
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/WOS_01a1f316'
B=Path('D:/gamelab_cache/wos/dlc_probe_01a1f316_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
batch=read(R/'美术资产/主城皮肤_批次_20261119/WOS/batch.json')
samples=read(R/'美术资产/主城皮肤_批次_20261119/WOS/原源10款复查.json')['records']
targets={r['id']:r for r in samples};selected=[]
for row in batch['records']:
 if row['id'] not in targets:continue
 refs=[v for v in row.get('exact_reference_lookups',[]) if v['field']=='module_id' and v['logical_asset']==targets[row['id']]['logical_asset'] and v.get('raw_url')]
 assert len(refs)==1
 selected.append((row,refs[0]))
assert len(selected)==10
def one(item):
 row,ref=item;expected=ref['index_match'];name=Path(expected['path']).name
 path=get('wos','download','city_dlc_01a1f316_20261120/'+name,parse=False,url=ref['raw_url'],max_bytes=4*2**20)
 raw=path.read_bytes();size_ok=len(raw)==expected['size'];md5=hashlib.md5(raw).hexdigest();md5_ok=md5==expected['md5']
 return {'id':row['id'],'name':row['name'],'logical_asset':ref['logical_asset'],'observed_raw_url':ref['raw_url'],'original_index':expected,'new_raw_path':str(path),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'md5':md5,'size_matches_index':size_ok,'md5_matches_index':md5_ok,'valid_root_payload':size_ok and md5_ok and len(raw)>60,'prior_empty_sample_same_bytes':hashlib.sha256(raw).hexdigest()==targets[row['id']]['sha256'],'has_dynamic':None,'qualified':False,'ready_for_gallery':False,'status':'blocked_source','reason':'当前接口原world仍仅60B，与1.34.19索引size/md5不符；官方1.33.9缓存patch/split清单不含此10根且无CDN基址，未闭合匹配版本的可读取原根/依赖；不能判静态或原资源不存在。'}
with ThreadPoolExecutor(max_workers=3) as pool:rows=list(pool.map(one,selected))
assert not any(r['valid_root_payload'] for r in rows),'If a valid root appears, continue original dependency and rendering pipeline instead of reporting blocked'
(A/'逐款JSON').mkdir(exist_ok=True)
for row in rows:(A/'逐款JSON'/(row['id']+'.json')).write_text(json.dumps(row,ensure_ascii=False,indent=2),encoding='utf-8')
data={'at':datetime.now().astimezone().isoformat(),'game':'WOS','ids':[r['id'] for r in rows],'configuration_count':10,'qualified_count':0,'new_A_B_C':[0,0,0],'ready_for_gallery':False,'records':rows,'official_cached_manifests':[str(B/'patch_1.33.9_304_27'),str(B/'split_1.33.9_304_27')],'official_manifest_audit':str(A/'原官方patch清单结构.json'),'cached_apk_version':'1.33.9/304','separate_index_version':'1.34.19, not established as equivalent','official_cdn_download_attempted':False,'official_cdn_blocker':'No evidenced CDN base URL in original cached manifests or bounded cached APK URL inspection; do not invent a URL or combine unbound versions.','prior_protection_boundary':'Original project provenance documents encrypted asset blocks/HTPX metadata; no decryption bypass or game installation attempted.','website_modified':False,'scope':'Only these10 precise world samples; do not generalize to all65 configured WOS skins or37 public references.'}
(A/'manifest.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
(A/'README.md').write_text('''# WOS主城：官方热更取源探针与接管

本次新增合格A/B/C=0/0/0。10个精确world重新取回仍全部60B，与独立1.34.19资源索引预期size/md5不符，字节均与前人空壳相同；逐款manifest/JSON保留HTTP回执、原URL、实际SHA及期待大小。仅证明这10个样本不可渲染，不判静态、不判所有WOS原源缺失。

已尝试沿Last War官方索引链：从原工程取回原客户端设备缓存patch_1.33.9_304_27与split_1.33.9_304_27，HTTP200且原JSON可解析。patch的data135/world2/config2/patch1；split的depends为空、assets有data/sound。两清单无CDN基址，且10个早期castle_dress_1~10均不在其中；split仅有另一个castle_dress_65条目。清单只是对应版本增量，不能假当全包依赖表。缓存APK1.33.9/304与另存1.34.19索引未闭合；二者不可混用。

只读扫描已有base.apk的assets、metadata及现有Lua约26.4MB，没有找到可据实构造下载URL的游戏CDN入口。没有对猜测URL发请求，也没有声称官方CDN失效；卡点是缺已证实的匹配版本CDN基址/完整资产清单及有效原bundle。原工程provenance/work说明资产块和metadata另有保护；本次不绕保护，不安装游戏、不下载新APK，不起Unity空跑。

证据入口：manifest.json、原官方patch清单结构.json、缓存客户端与官方入口审计.json、缓存APK_URL字节审计.json；新HTTP回执及原patch在D:/gamelab_cache/wos/dlc_probe_01a1f316_20261120，逐款新样本在D:/gamelab_cache/skin_catalog_8games_20261117/wos/city_dlc_01a1f316_20261120。

接管下一步：先获得已验证的同版本CDN/完整原索引（或有效原bundle与依赖闭包），逐款核size/md5/SHA和实际Unity对象，再判动态、原动作和组件；可读取且闭包完整后才接原通道渲染。不要重下60B空壳、不要把UI/宣传图当world动态，不直接套LW2019头给WOS。网页仍仅夜班写。
''',encoding='utf-8')
print(json.dumps({'result':'BLOCKED_SOURCE','ids':data['ids'],'actual_bytes':[r['bytes'] for r in rows],'valid_roots':0,'manifest':str(A/'manifest.json')},ensure_ascii=False))
