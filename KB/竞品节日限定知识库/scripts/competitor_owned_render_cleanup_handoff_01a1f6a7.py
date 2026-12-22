"""Publish a separate cleanup receipt pointer, leaving frozen render manifests byte-for-byte unchanged."""
import json,hashlib
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';S=A/'LW角色发黑_01a1f6a7/冲刺_1356';D=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
receipts=[p for p in (D/'渲染目录清理_1450').glob('*/执行回执.json') if read(p).get('execute')];receipt=max(receipts,key=lambda p:p.stat().st_mtime);m=read(receipt);assert not m['errors'] and m['retained_links_verified_unchanged'] and not m['source_host_final_media_metadata_contact_files_deleted']
pointer=read(S/'150款报审总索引_当前指针.json');assert sha(Path(pointer['path']))==pointer['sha256'];review=read(Path(pointer['path']));assert len(review['records'])==150
for r in review['records']:
 for k in ['cover','detail','mp4','original_frames']:assert Path(r[k]['path']).is_file() and Path(r[k]['path']).stat().st_size==r[k]['bytes'],(r['id'],k)
ss=A/'SS_01a1f6a7/交库_日间默认形态_1350/manifest.json';ss_pointer=read(A/'SS_01a1f6a7/已上线原帧清理_当前指针.json');assert sha(ss)==ss_pointer['frozen_manifest_SHA256'];ss_records=read(ss)['records'];assert len(ss_records)==40
for r in ss_records:
 for k in ['cover','detail','mp4']:assert Path(r[k]['path']).is_file()
proof={'at':datetime.now().astimezone().isoformat(),'authorization':'User-forwarded leader14:50 own render cleanup','receipt':str(receipt),'receipt_sha256':sha(receipt),'deleted_files':m['deleted_files'],'deleted_ids':m['deleted_ids'],'released_content_GiB_estimate':m['released_content_GiB_estimate'],'deleted_scope':'Only194 superseded16024 R2 technical probe PNG leaves; metadata retained, real original old PNG and reviewed R3 replacement preserved','preserved_LW_local_media_and_new_PNG_archives':600,'preserved_SS_GIF_fullGIF_MP4':120,'frozen_LW_index_unchanged':True,'frozen_SS_manifest_unchanged':True,'after_free_GiB':m['after_free_GiB'],'new_pending_LW_media_deleted':False,'original_sources_hosts_scripts_contacts_metadata_deleted':False}
(S/'渲染清理1450_当前指针.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
text='# 本窗渲染目录清理回执\n\n用户14:50授权已执行。仅删除E本窗LWLight下16024旧R2技术探针的194张PNG，估算释放'+str(m['released_content_GiB_estimate'])+'GiB；该探针首时钟不齐，已由严格同帧R3版本取代。完整逐文件日志及保留属性快照见同目录。\n\n保留26306文件及链接校验通过；600份LW新媒体/原帧ZIP和120份SS成品仍在，两份冻结总manifest未变。原始bundle/源闭包、宿主/构建脚本、接触表及全部JSON保留，待批新版不动。C/D/E余量GiB：'+str(m['after_free_GiB'])+'。未移动/删除其他窗口目录，未新写E。\n'
(receipt.parent/'README.md').write_text(text,encoding='utf-8');print(json.dumps(proof,ensure_ascii=False))
