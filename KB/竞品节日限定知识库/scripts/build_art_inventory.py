"""Build the first evidence-linked holiday art register from actual cached sources."""
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path
from pns_probe import rows

ROOT = Path(__file__).resolve().parent.parent
CACHE = Path(r'D:\gamelab_cache\art_inventory_20261117')
BASE = 'https://gamelab.tap4fun.com'


def catalogs(pattern):
    for path in sorted(CACHE.glob(pattern)):
        if path.name.endswith('.receipt.json'):
            continue
        data = json.loads(path.read_text(encoding='utf-8'))
        assert isinstance(data.get('items'), list), path
        yield path, data


def main():
    out = ROOT/'美术资产'
    out.mkdir(exist_ok=True)
    skins = json.loads((CACHE/'wos_seasonal_skin_chains.json').read_text(encoding='utf-8'))
    bundle_refs = {r['skin_id']:r for r in json.loads((CACHE/'wos_skin_bundle_refs.json').read_text(encoding='utf-8'))}
    distribution = json.loads((CACHE/'wos_skin_distribution_evidence.json').read_text(encoding='utf-8'))
    variants = {r['skin_id']:r['items'] for r in distribution['related_items']}
    records = []
    for s in skins:
        r = s['resource']
        refs = bundle_refs[s['id']]
        related = variants[s['id']]
        item_ids = {v['id'] for v in related}
        channel_rows = [h for h in distribution['hits'] if any(item_ids.intersection(v) for v in h['fields'].values())]
        channel = ('阶段表已核3天/14天体验；永久仅接排名预览，名次段/实发/付费权限仍缺' if s['id'] in ['6000080','6000170','6000230'] else
                   '累充2502003第5档reward_5含永久行军，门槛原值30000；现金单位/服务器计点未核' if s['id']=='6030090' else
                   '尚未接到实际活动/礼包；不能按题材认定当期投放')
        theme = ('圣诞题材' if any(k in str(r).lower() for k in ['christmas','xmas']) else
                 '南瓜题材' if 'pumpkin' in str(r).lower() else
                 '复活节题材' if 'easter' in str(r).lower() else '兔子题材')
        records.append({'key': 'WOS-SKIN-'+s['id'], 'game': 'WOS', 'kind': '主城外观' if s['category']=='城镇' else '行军外观',
                        'theme': theme+'（资源线索，具体节日档期未证）',
                        'name': s['name'], 'version': '目录标记raw_1.34.19；不与1.33.9拼接',
                        'skin_id': s['id'], 'item_id': s['skin']['permanent_item'],
                        'duration': '永久道具（原名称/描述）', 'icon_key': r['skin_icon'],
                        'resource_keys': {k:r[k] for k in ['module_id','module_id_l','module_id_m','furnace_module_id','law_module_id','skin_scene_effect'] if r[k]},
                        'asset_status': f"资源key及{len(refs['manifest_entries'])}项源bundle索引已定位；独立原件/预览待补",
                        'distribution': channel, 'duration_variants':related, 'channel_evidence':channel_rows,
                        'bundle_manifest':refs,
                        'source': str(CACHE/'wos_seasonal_skin_chains.json'),
                        'source_rows': ['skin_config.id='+s['id'], 'skin_resources.id='+s['id'], 'item_config.id='+s['skin']['permanent_item']],
                        'source_urls': [BASE+'/api/game-files/wos/package_tables/raw_1.34.19/'+f for f in ['skin_config.csv','skin_resources.csv','item_config.csv','lang_zh_cn.csv']],
                        'report': '../WOS/外观投放_体验阶段奖励与永久预览.md' if channel_rows else '../WOS/1.34.19目录_节日外观资源增补.md'})
    items = {r['id']:r for r in rows('item')}
    for iid, kind, name, way, report in [
        ('30102767','主城外观','灵蛇启运','春节进度基础轨29级，经验5530；免费权限不等于零付费达成','春节免费轨二十九级永久城装与领奖期.md'),
        ('31105096','行军外观','圣诞鹿车','圣诞第三付费轨28级，经验3530；权限USD19.99回退价，不是完成总成本','圣诞第三轨永久鹿车与同进度盟友礼物.md')]:
        item = items[iid]
        records.append({'key':'PNS-ITEM-'+iid, 'game':'P&S', 'kind':kind,'name':name,
                        'theme':'春节活动' if iid=='30102767' else '圣诞活动',
                        'version':'7.0.299/369，VersionTime7.2.654', 'item_id':iid,'duration':'永久',
                        'icon_key':item['icon'],'resource_keys':{}, 'asset_status':'道具及投放已核；完整模型/动作/特效原件待补',
                        'distribution':way,'source':str(Path(r'D:\gamelab_cache\puzzles_and_survival\probe_20261116\tables\item.csv')),
                        'source_rows':['item.id='+iid], 'report':'../PuzzlesAndSurvival/'+report})
    for p, data in catalogs('wos_models_p*.json'):
        for a in data['items']:
            if not any(k in a['name'] for k in ['halloween2026','moonfestival2026','thanksgiving2026']):
                continue
            records.append({'key':'WOS-MESH-'+a['name'], 'game':'WOS','kind':'节日活动美术','name':a['name'],
                            'theme':'资源名含'+('halloween2026' if 'halloween' in a['name'] else 'moonfestival2026' if 'moonfestival' in a['name'] else 'thanksgiving2026')+'；非上线时间证据',
                            'version': '成品目录generated_at='+str(data.get('generated_at'))+'；不冒认同包版本',
                            'resource_keys':{'asset_id':a['id']},'asset_status':'成品目录已定位，特效网格，不是完整登录图',
                            'distribution':'仅资源命名含节日/年份；实际界面和档期未绑定',
                            'source':str(p),'source_urls':[BASE+a['url']],
                            'main_url':BASE+a['main_url'],'preview_url':BASE+a['preview'],'thumbnail_url':BASE+a['thumb'],
                            'report':'../WOS/1.34.19目录_节日外观资源增补.md'})
    for key, name, path, status in [
        ('LAP-UI-01','寻觅彩蛋原界面prefab',Path(r'D:\gamelab_cache\ui_review_20261117\bundles\asylum_luckydrawactivitysub.assetbundles'),'原bundle已取；283节点，含七蛋、日期、礼包购买区'),
        ('LAP-UI-02','寻觅彩蛋木台原背景',Path(r'D:\gamelab_cache\ui_review_20261117\asylum_atlas\bg_fhj_01.png'),'原图集切片已取；不是整屏截图')]:
        assert path.is_file()
        records.append({'key':key,'game':'Last Asylum','kind':'节日活动美术','name':name,'version':'1.0.108/108资料批次，资源自身版号未独立绑定',
                        'theme':'彩蛋/复活节题材',
                        'resource_keys':{},'asset_status':status,'distribution':'820010101寻觅彩蛋，逐日礼包与七蛋共用界面',
                        'local_path':str(path),'source':str(Path(r'D:\gamelab_cache\ui_review_20261117\asylum_prefab_nodes.json')),
                        'report':'../两款SKU_真实流程与UI_20261117.md'})
    records.append({'key':'PNS-UI-01','game':'P&S','kind':'节日活动美术','name':'五周年七天签到界面参考','version':'玩家视频2025-08-05，包版号未绑定',
                    'theme':'五周年活动',
                    'resource_keys':{},'asset_status':'实机原帧参考；不是可直接提取的界面源文件',
                    'distribution':'七天免费/付费两列，首日永久聊天气泡',
                    'local_path':r'D:\gamelab_cache\ui_review_20261117\pns_7day_bottom_0020.png',
                    'source':'https://www.youtube.com/watch?v=-B_KbUV9HWI&t=20','report':'../两款SKU_真实流程与UI_20261117.md'})
    gallery_city = json.loads((CACHE/'wos_gallery_city_identity.json').read_text(encoding='utf-8'))
    resource = gallery_city['resource']
    records.append({'key':'WOS-SKIN-6000530','game':'WOS','kind':'主城外观','name':'守望春日',
                    'theme':'复活节配置资源线索','version':'目录标记raw_1.34.19；与2026-04-01视频分开标版',
                    'skin_id':'6000530','item_id':'302656','duration':'永久；另有30/14/3天版本',
                    'icon_key':resource['skin_icon'],
                    'resource_keys':{k:resource[k] for k in ['module_id','furnace_module_id','law_module_id']},
                    'duration_variants':gallery_city['items'],'bundle_manifest':gallery_city['bundle_manifest'],
                    'asset_status':'配置及源bundle索引定位；完整模型未取；视频城装造型仅独立参考，未绑定同版ID',
                    'distribution':'活动预览302656；视频商店永久城装45000代币与付费轨14天城装分开，不据视频反填后台投放行',
                    'source':str(CACHE/'wos_gallery_city_identity.json'),
                    'report':'../WOS/焕彩画廊_购买解锁双倍每日任务奖励.md'})
    records.append({'key':'WOS-UI-04','game':'WOS','kind':'节日活动美术','name':'焕彩画廊实机界面与背景资源key',
                    'theme':'复活节规则及配置对应','version':'目录标记raw_1.34.19；实机视频2026-04-01版号未绑定',
                    'resource_keys':{'banner':'easter2026_passcheck_single_bg_601'},
                    'asset_status':'原帧已取：奖励、两档购买弹窗、每日任务、商店与城装；背景原图/prefab未取',
                    'local_path':str(CACHE/'wos_gallery_epic_0407.png'),
                    'reference_url':'https://www.youtube.com/watch?v=O-GIC2xXmnU&t=247',
                    'distribution':'2422011焕彩画廊，付费轨附购买后双倍每日任务权益；两档显示价5,99 $/23,99 $，ISO币种和特殊购买分支未核',
                    'source':str(CACHE/'wos_easter26_multiplier_evidence.json'),
                    'report':'../WOS/焕彩画廊_购买解锁双倍每日任务奖励.md'})
    image_map = CACHE/'skin_image_sources.json'
    if image_map.is_file():
        images = json.loads(image_map.read_text(encoding='utf-8'))
        for record in records:
            if record['key'] in images:
                record['preview_image'] = images[record['key']]
    assert len({r['key'] for r in records}) == len(records)
    for r in records:
        assert (out/r['report']).resolve().is_file(), r['report']
        if r.get('local_path'):
            assert Path(r['local_path']).is_file()
    coverage = []
    for pattern, label, expected in [('wos_models_p*.json','WOS全部3D成品目录',241),
                                     ('puzzles_and_survival_models_p*.json','P&S全部3D成品目录',80),
                                     ('last_war_buildings_p*.json','Last War建筑类3D成品目录',149)]:
        found = [a for _, data in catalogs(pattern) for a in data['items']]
        assert len(found) == len({a['id'] for a in found}) == expected
        coverage.append({'scope':label,'listed':len(found),'total':expected})
    payload = {'scope':'首批种子记录；资源存在/配置定位/投放关联分别记，不代表全库完成',
               'records':records,'counts':dict(Counter(r['kind'] for r in records)),'catalog_coverage':coverage,
               'source_cache':str(CACHE),'validation':'source links/local files/counts checked'}
    (out/'资产索引.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
    lines = ['# 节日、主城与行军美术资产', '',
             '**固定网页入口：** [资源与下载目录 HTML](资源与下载入口.html)（随调研重建、30秒自动刷新）。另存[文字清单](资源与下载入口.md)。当前只记现有资源与下载位置，不展开模型提取。', '',
             '用途：为节日包装和新SKU讨论查找外观与活动美术参考，并关联已有玩法/投放资料。2026-11-17用户新增范围；录屏只在进一步探究时补。', '',
             '完整八款目录与游戏/题材筛选见[文字清单](资源与下载入口.md)和[八款完整索引](八款游戏皮肤索引.json)；特殊套装、错误占位图排除与特效 GIF 状态见[修订与接管](八款资源目录_修订与接管.md)。', '',
             f"以下为早期 **{len(records)}条种子记录**：主城{payload['counts']['主城外观']}、行军{payload['counts']['行军外观']}、活动相关{payload['counts']['节日活动美术']}。种子字段与源URL见[资产索引JSON](资产索引.json)，不能当当前完整目录总量。", '',
             '## 怎么读状态', '',
             '- 配置中定位：已核外观、道具、图标与模型key；还不能说模型文件已下载或可预览。',
             '- 原件已取：有本地原bundle/图集/切片，注明实际类型；组件图不冒充整屏。',
             '- 参考截图：仅供看实际表现，不当作原始可编辑资产。',
             '- 资源候选：名称有节日信息但活动/版本未绑定；不推断已上线、独占或获取渠道。', '',
             '## 主城与行军外观', '',
             '|游戏|类型|外观|ID / 永久道具|图标 / 模型key|已知投放与缺口|', '|---|---|---|---|---|---|']
    for r in records:
        if r['kind'] not in ['主城外观','行军外观']: continue
        ids = r.get('skin_id','—')+' / '+r['item_id']
        keys = r['icon_key']+'；'+ '；'.join(r['resource_keys'].values())
        lines.append('|'+ '|'.join([r['game'],r['kind'],f"[{r['name']}]({r['report']})",ids,keys,r['distribution']])+'|')
    lines += ['', 'WOS上表来自独立raw_1.34.19目录：五款城镇与四款行军，不与旧1.33.9机制报告拼表。前八款由节日关键词筛选；守望春日由画廊活动预览续接。已追到源bundle索引中的文件名、MD5与大小，未取得独立原件；MD5是源索引声明，不是本次下载校验。三城体验与一行军累充已接上，永久排名预览不当实发。视频造型、显示价和配置ID未冒称同版绑定。P&S两款投放来自原有已闭合配置链，成品仍待补。', '',
              '## 活动界面与包装资源', '', '|游戏|资源|取得状态|来源/关联|','|---|---|---|---|']
    for r in records:
        if r['kind'] != '节日活动美术': continue
        lines.append('|'+ '|'.join([r['game'],r['name'],r['asset_status'],f"[机制与来源]({r['report']})；{r['distribution']}"])+'|')
    lines += ['', '## 后续固定记录字段', '',
              '游戏/节日或题材、包与资源版本、外观名称/类型、永久或体验期限、道具ID/实体ID、图标与模型/动作/特效key、实际文件URL、预览/缩略图、本地D盘路径、投放渠道/价位/概率出处，以及明确未取到的部分。有关联证据才填写节日/渠道/价格；没有就保留待补，不以文件名补规则。', '',
              '取数优先查成品目录和原索引，按total翻页；原件按需下载到D盘，不批量拉无关模型/贴图。包版号、目录版号、成品生成日期分别记录。仅作研究参考；来源标签原样保留。', '',
              '本轮目录核查：WOS 241/241、P&S 80/80为3D成品；Last War 149/149仅建筑类。目录计数不等于节日外观数量；未检索所有资源类型，不由无匹配认定不存在。原响应及HTTP回执在 `D:\\gamelab_cache\\art_inventory_20261117\\`。', '',
              '入口：[当前资料完整度](../资料完整度_当前口径.md) / [玩法与SKU筛选](../按上周讨论方向筛选_20261117.md) / [知识库README](../README.md)。']
    (out/'README.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    (out/'validation.json').write_text(json.dumps({'result':'PASS','meaning':'索引来源/本地文件/文档引用与目录分页计数校验，不是美术完整性或实机验证',
        'records':len(records),'counts':payload['counts'],'catalog_coverage':coverage},ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'records':len(records),'counts':payload['counts'],'coverage':coverage},ensure_ascii=False))
    # One research update rebuilds the Markdown directory and the same HTML entry.
    subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('build_skin_download_index.py'))],check=True)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
