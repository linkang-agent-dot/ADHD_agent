"""Build a short resource/download directory, without downloading or unpacking models."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = Path(r'D:\gamelab_cache\art_inventory_20261117')
BASE = 'https://gamelab.tap4fun.com'
if (ROOT/'美术资产/八款游戏皮肤索引.json').is_file():
    from build_eight_skin_catalog import build as build_catalog
    build_catalog()
    full=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))
    lines=['# 八款游戏外显资源目录','','[打开实图图库](资源与下载入口.html) · [完整索引JSON](八款游戏皮肤索引.json) · [当前图库覆盖与缺口](外显图库_当前覆盖.md)','',
           '收录主城、行军、头像框、铭牌、气泡、迁城、护卫等外显及独立公开参考。含默认/升级形态；不是独立SKU数。期限道具按实体合并，公开图鉴未冒认包内ID。','',
           '|游戏|主城|行军|其它外观|有图|模型成品已定位|','|---|---:|---:|---:|---:|---:|']
    for g in full['coverage']:
        k=g['kinds'];other=g['records']-k.get('主城外观',0)-k.get('行军外观',0)
        lines.append(f"|{g['game']}|{k.get('主城外观',0)}|{k.get('行军外观',0)}|{other}|{g['images']}|{g['model_matches']}|")
    lines+=['','Last Asylum的marchskin导出为0行，仅表示当前资料缺口。图库只展示已取得可靠原图的条目；未定位原图的记录单独保留清单，不把空卡当作资源展示。大文件与原图均D盘。']
    lines+=['',f"特殊外显：另列 {len(full.get('special_sets',[]))} 组 SS 套装，含成员、收集奖励与原始配置行；Last War VIP18 定制外显排除通用礼盒占位图。",'',
            '支持游戏、题材、类型、资源状态筛选。主城特效只用原始 VFX 播放 GIF；导出报错或缺材质明确标不完整。详见[修订与接管](八款资源目录_修订与接管.md)。']
    (ROOT/'美术资产/资源与下载入口.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    from build_resource_hub import build
    build()
    sys.exit(0)
art = json.loads((ROOT/'美术资产/资产索引.json').read_text(encoding='utf-8'))
skins = [r for r in art['records'] if r['kind'] in ['主城外观','行军外观']]
archive_listing = json.loads((CACHE/'wos_art_entries.json').read_text(encoding='utf-8'))
archive = next(r for r in archive_listing['items'] if r['name']=='whiteout_survival-art.tar.gz' and not r['dir'])
catalogs = {}
for game,pattern in [('WOS','wos_models_p*.json'),('P&S','puzzles_and_survival_models_p*.json')]:
    catalogs[game] = [a for p in CACHE.glob(pattern) if not p.name.endswith('.receipt.json')
                      for a in json.loads(p.read_text(encoding='utf-8'))['items']]
assert len(catalogs['WOS'])==241 and len(catalogs['P&S'])==80
lines = ['# 相关皮肤：资源与下载入口','',
         '[打开持续更新的HTML目录](资源与下载入口.html)','',
         '当前只记录有哪些资源、在哪里找/下载；不下载、不拆包、不展开材质动作细节。','',
         '## 去哪里找','',
         '|游戏|目前查到的资源|gamelab内的路径|', '|---|---|---|',
         '|WOS|3D成品目录241项（建筑场景道具171、角色生物70）；另有原始美术总包|选择WOS → 美术成品 → 3D模型；原包在游戏包 → `art/whiteout_survival-art.tar.gz`|',
         '|P&S|3D成品目录80项（道具41、建筑17、怪物14、角色7、场景1）|选择Puzzles & Survival → 美术成品 → 3D模型；原资源目录在游戏包 → `bundles/`、`assets/`|',
         '|Last War|已查建筑类3D成品149项，非全类型总量|选择Last War → 美术成品 → 3D模型 → 建筑|','',
         f'[打开gamelab]({BASE}) · [WOS原始美术总包文件地址]({BASE+archive["url"]})（按站点权限访问）。总包可见不代表已逐件确认下列皮肤都在包内。','',
         '## 这批相关皮肤','',
         '|游戏|类型|皮肤|目前定位到哪里|', '|---|---|---|---|']
result = []
for r in skins:
    keys = list(r['resource_keys'].values())
    matches = [a for a in catalogs.get(r['game'],[]) if a['name'] in keys]
    if matches:
        state = '3D成品：'+'、'.join(f'[{a["name"]}]({BASE+a["url"]})' for a in matches)
    elif r['game']=='WOS':
        state = '原始资源索引已定位；3D成品未匹配。检索：`'+r['resource_keys']['module_id']+'`'
    else:
        state = '已知道具/图标；对应独立模型入口未定位'
    lines.append('|'+ '|'.join([r['game'],r['kind'],r['name'],state])+'|')
    result.append({'name':r['name'],'game':r['game'],'state':state,'matched_assets':matches})
lines += ['',
          'WOS九款皮肤的具体源bundle名保留在[原资产索引](资产索引.json)，可按需再取；这里不把索引文件名编成下载链接。P&S两款暂不写“模型已拿到”。目录数是模型总量，不是节日皮肤数量。','',
          '核查日期：2026-11-17。来源：gamelab目录响应及本库资产索引；本次仅查询小目录，没有下载模型或总包。']
out = ROOT/'美术资产/资源与下载入口.md'
out.write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(json.dumps({'output':str(out),'skins':len(result),'matched_finished_models':sum(len(r['matched_assets']) for r in result),'downloaded_models':0},ensure_ascii=False))
from build_resource_hub import build
build()
