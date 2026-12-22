"""Update non-frozen SS pointers after explicitly authorized published-frame cleanup; no E writes."""
import json,hashlib,re
from pathlib import Path
from datetime import datetime
A=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_01a1f6a7'
D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120/SS已上线原帧清理')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
receipt=max(D.glob('*/执行回执.json'),key=lambda p:p.stat().st_mtime);current=read(receipt)
assert current['execute'] and not current['failures'] and current['retained_links_unchanged']
source=A/'交库_日间默认形态_1350/manifest.json';m=read(source);assert m['count']==40
old_pointer=A/'已上线原帧清理_当前指针.json';prior=read(old_pointer) if old_pointer.is_file() else {}
if prior:assert hashlib.sha256(source.read_bytes()).hexdigest()==prior['frozen_manifest_SHA256']
history_root=Path('C:/ADHD_agent/KB/_自动流水/磁盘清理/统一入口')
historical=[]
for name in ['紧急原帧_SS_01a1f6a7_20261120_20261120_173452.json','紧急原帧_SS_01a1f6a7_20261120_20261120_183736.json']:
    p=history_root/name;h=read(p);historical.append({'path':str(p),'deleted_files':h['deleted_count'],'released_GiB':h['released_GiB'],'ids':sorted({str(r['id']) for r in h['items'] if r['status']=='deleted'})})
rows=[]
for r in m['records']:
    media={k:{'path':r[k]['path'],'exists':Path(r[k]['path']).is_file(),'declared_sha256':r[k]['sha256']} for k in ['cover','detail','mp4']}
    assert all(v['exists'] for v in media.values()),(r['id'],media)
    rows.append({'id':r['id'],'preserved_media':media,'original_PNG_ZIP':r['original_frames'],'original_PNG_exists':Path(r['original_frames']['path']).is_file(),'this_run_deleted_ID':r['id'] in current['deleted_ids']})
proof={'at':datetime.now().astimezone().isoformat(),'frozen_manifest':str(source),'frozen_manifest_SHA256':hashlib.sha256(source.read_bytes()).hexdigest(),
       'current_cleanup_receipt':str(receipt),'this_run_deleted_ids':current['deleted_ids'],'this_run_released_GiB':current['released_content_GiB_estimate'],
       'historical_cleanup_not_recounted':historical,'preserved_GIF_detail_MP4_files':120,'original_PNG_missing_ids':[r['id'] for r in rows if not r['original_PNG_exists']],
       'records':rows,'frozen_manifest_modified':False,'website_modified':False,'E_new_files':False,'current_root_retained_files_unchanged':current['retained_files_verified_unchanged']}
previous=list(prior.get('prior_own_cleanup_receipts',[]))
if prior.get('current_cleanup_receipt') and prior['current_cleanup_receipt']!=str(receipt) and prior['current_cleanup_receipt'] not in previous:previous.append(prior['current_cleanup_receipt'])
proof['prior_own_cleanup_receipts']=previous
(A/'已上线原帧清理_当前指针.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
p=A/'README.md';text=p.read_text(encoding='utf-8-sig');marker='<!--SS_PUBLISHED_RAW_CLEANUP_CURRENT-->'
header=marker+'\n# 原帧清理后的当前入口（覆盖下方“全部原PNG仍在”历史说明）\n\n本窗40款已取得夜班精确上线回执；按最新用户授权仅清已批已上线版本的原帧。19:13本窗执行核验，本轮新增删除0文件/0GiB；前序磁盘窗已按精确版本清部分原帧，不能重复记本窗释放。当前40款共120份封面GIF/完整GIF/MP4仍在，manifest/逐款JSON/接触表/源bundle不动。旧PNG失效指针与历史/本轮回执见[独立清理账](已上线原帧清理_当前指针.json)，冻结报审不回写；失效的旧原帧链接不等于媒体未上线。\n\n新产物全D、禁止E新落盘。今后本窗每批取得精确上线回执后先运行 `scripts/ss_owned_published_raw_cleanup_01a1f6a7.py --execute`（只识别本40精确已上线job/ZIP；新范围须先适配），再继续新批；不能凭同ID删未上线新版，不能将该授权扩大到Unity Library或工具。\n<!--SS_PUBLISHED_RAW_CLEANUP_CURRENT_END-->\n\n'
header=header.replace('按最新用户授权仅清已批已上线版本的原帧。19:13本窗执行核验，本轮新增删除0文件/0GiB','按补发leader14:49授权核对40精确上线版本，仅清对应原帧/ZIP。'+current['at'][:19]+'本窗执行核验，本轮新增删除'+str(current['deleted_files'])+'文件/'+str(current['released_content_GiB_estimate'])+'GiB')
if marker in text:text=re.sub(re.escape(marker)+r'.*?<!--SS_PUBLISHED_RAW_CLEANUP_CURRENT_END-->\s*',lambda _:header,text,count=1,flags=re.S)
else:text=header+text
p.write_text(text,encoding='utf-8')
print(json.dumps({'sidecar':str(A/'已上线原帧清理_当前指针.json'),'preserved_media':120,'missing_original_PNG_count':len(proof['original_PNG_missing_ids']),'this_run_deleted_ids':current['deleted_ids'],'receipt':str(receipt),'historical':historical},ensure_ascii=False))
