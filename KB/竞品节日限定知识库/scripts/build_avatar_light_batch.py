"""Archive one static preview per LA frame; existing videos are retained, never required."""
import csv,hashlib,json
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
CASE=ROOT/'美术资产/LA_真机展示/原客户端续取证'
index=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records']
records=[r for r in index if r.get('project')=='last_asylum' and r['kind']=='头像框' and not r.get('is_default') and r['name']!='默认']
rows=[]
for r in records:
    ident=r['key'].rsplit('-',1)[-1]
    with Path(r['source']).open(encoding='utf-8-sig',newline='') as f:source=next(x for x in csv.DictReader(f) if x['id']==ident)
    assert source['name']==r['name'] and source['model']==r['resource_keys']['model']
    image=r.get('preview_image') or {};path=Path(image['path']) if image.get('path') else None
    available=bool(path and path.is_file() and (r.get('original_client_presentation') or r.get('original_client_still')))
    rows.append({'id':r['key'],'skin_id':ident,'name':r['name'],'model':source['model'],'source_table':r['source'],'source_row':'MapSkinInfo.id='+ident,'version':r['version'],'image':str(path) if available else None,'image_sha256':hashlib.sha256(path.read_bytes()).hexdigest() if available else None,'existing_video_retained':bool(r.get('original_client_presentation')),'status':'原客户端正常预览静图已有' if available else '未取到：原LA设备被其它job占用；不编造预览、不为头像框等待或补视频'})
result={'at':datetime.now().astimezone().isoformat(),'policy':'头像框每款一张静图+名称+来源，整批一次线上验收；不要求逐款视频或逐款GUI收口。已有视频保留。','total':len(rows),'available':sum(bool(r['image']) for r in rows),'missing':sum(not r['image'] for r in rows),'batch_status':'partial_source_unavailable' if any(not r['image'] for r in rows) else 'ready_for_batch_online_verification','rows':rows}
p=CASE/'头像框轻量批_20261119.json';p.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
lines=['# LA头像框轻量批','',result['policy'],'',f'当前{result["available"]}/{result["total"]}款有正常预览静图；{result["missing"]}款未取到，列缺口，不称全收齐。已有7款已经在网页，本批只做一次静图线上核验。','', '| ID | 名称 | 资源名 | 静图状态 | 来源 |','|---|---|---|---|---|']
lines += [f'| {r["skin_id"]} | {r["name"]} | {r["model"]} | {r["status"]} | {r["source_row"]} / {r["version"]} |' for r in rows]
lines += ['', '逐款图片路径、SHA与原表路径见同名JSON。5款缺图不占用动态主线时间；后续原机空闲时可顺手补，不再补9款头像框MP4。']
(CASE/'头像框轻量批_20261119.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(json.dumps({'output':str(p),'available':result['available'],'missing':result['missing'],'total':result['total']},ensure_ascii=False))
