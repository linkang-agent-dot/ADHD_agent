"""Write the handover and coverage report from the actually published gallery payload."""
import hashlib,json,re
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
ART=ROOT/'美术资产'
page=CACHE/'八款游戏_皮肤资源.html'
text=page.read_text(encoding='utf-8');data=json.loads(re.search(r'id="resource-data">(.*?)</script>',text,re.S).group(1))
by_id={r['id']:r for r in data['records']}
def media(r):return bool(r['image']) or r['kind']=='外显套装' and any(by_id.get(m['record_id'],{}).get('image') for m in r['members'])
shown=[r for r in data['records'] if media(r) and not r['is_default'] and r['name']!='无特效']
groups={}
for r in shown:groups.setdefault((r['game'],r['kind'],r['image']['ref']) if r['image'] else r['id'],r)
cards=list(groups.values());counts=dict(Counter(r['kind'] for r in cards))
report={'url':'https://demo.tap4fun.com/gamelab-skin-library_c201/','source_records':len(data['records']),
 'records_with_images':sum(bool(r['image']) for r in data['records']),'unique_image_files':len(data['image_pool']),
 'shown_cards':len(cards),'shown_kinds':counts,'sets_registered':sum(r['kind']=='外显套装' for r in data['records']),
 'sets_with_any_member_image':sum(r['kind']=='外显套装' for r in shown),
 'vip_custom_records':sum(r['special_type']=='定制外显' for r in data['records']),
 'missing_original_records':sum(not media(r) for r in data['records']),
 'records_with_static_acquisition_references':sum(bool(r.get('acquisition_evidence')) for r in data['records']),
 'page_sha256':hashlib.sha256(page.read_bytes()).hexdigest(),'updated_at':data['updated_at'],
 'limits':['Not all appearances have been visually recovered. Missing-original entries are retained separately and not shown as empty gallery cards.',
           'Public WOS references are not automatically bound to package IDs; SS official sheets are intact multi-skin references, not one recovered skin each.',
           'Raw SS index: 83192 containers / 3685 bundles, only 14 configured appearance records matched exact image keys; no configured model key matched. This is an index-search boundary, not proof of absence from the entire game.']}
(ART/'外显图库_当前覆盖.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
lines=['# 八款外显图库：当前覆盖','','[公司登录 Demo]('+report['url']+') · [本地固定入口](资源与下载入口.html) · [完整源索引](八款游戏皮肤索引.json)','',
 f"当前源记录 {report['source_records']} 条，{report['records_with_images']} 条已关联图片/播放，{report['unique_image_files']} 份不同图像文件。排除默认样式并合并同图后，网页直接展示 **{report['shown_cards']} 张卡片**。计数包含版本/升级/期限与公开参考，不是付费SKU数量。",'',
 f"另登记 {report['sets_registered']} 组套装，只有 {report['sets_with_any_member_image']} 组目前取得至少一件成员原图。**没有全量补齐**：{report['missing_original_records']} 条尚未取得可靠原图，单独保留来源核查记录，不用“外观待补 / 成员见详情”空卡冒充资源。",'',
 '|游戏|直接可看卡片|已关联图像记录|源记录|','|---|---:|---:|---:|']
for game in ['WOS','Last War','Last Z','Dark War','Last Asylum','P&S','Top Force','SS']:
    rs=[r for r in data['records'] if r['game']==game]
    lines.append('|'+game+'|'+str(sum(r['game']==game for r in cards))+'|'+str(sum(bool(r['image']) for r in rs))+'|'+str(len(rs))+'|')
lines+=['','|可看类型|卡片数|','|---|---:|']+[f'|{kind}|{count}|' for kind,count in counts.items()]
lines+=['','## 投放与预览边界','',
 f"{report['records_with_static_acquisition_references']} 条记录关联到本地实际奖励/礼包/商店字段中的物品ID引用；每条保留表、主键、字段与原值。原始价格/权重不擅自换算现金、币种或概率；资源存在本身不证明在售。",'',
 '- 城镇/行军：79款有对应模型时优先使用实际模型预览，避免未解锁礼盒。Dark War圣诞礼颂10019已切到A_Skin_ShengDanJie模型；Last War通用VIP18礼盒继续排除。普通升级城装有advanced字段不等于VIP18定制，已修正此前扩大排除的错误。',
 '- 铭牌、头像框、聊天气泡/表情、迁城、护卫、城防、护盾、称号等独立分类。Top Force原类型5/6/7分别迁城、聊天表情、聊天气泡；SS lord_title是头像框，title_outlook是称号。',
 '- 主城特效：7份原始播放GIF，2份未见导出报错，5份明确标不完整；不以ICON作为主城特效实际播放。',
 '- WOS新增191张公开图鉴原图，未反填包内ID；SS官方社区8张整张图解不裁成单款、不冒称8款已复原模型。',
 '- SS已核可取的83192项源容器/3685个bundle元数据，仅14条外显记录命中精确图片键，0条命中配置模型键；缺图不是仅UI页面没加载，也不能据此声称全游戏不存在。',
 '- 当前页面体积约62MB，自包含内嵌图片；原件、公开参考、下载回执、截图均D盘。', '',
 '## 更新和验收入口','',
 '1. 原始UI索引：collect_ui_catalogs.py；其他外显：extend_other_appearances.py；实际图片：fill_appearance_images.py；模型优先：prefer_actual_skin_previews.py。',
 '2. 公开参考：collect_wos_public_gallery.py / collect_ss_official_visuals.py；SS原始索引缺口：probe_ss_resource_boundary.py / inspect_raw_appearance_matches.py。',
 '3. build_eight_skin_catalog.py → build_resource_hub.py → prepare_skin_demo.py（前安检→公司登录闸门→再安检）。',
 '4. verify_appearance_gallery.py、GUI finish；覆盖同一Demo地址后verify_appearance_gallery.py --online。旧resource_hub_checks.py / verify_skin_hub.py是旧列表验收，不再作为当前图库验收入口。',
 '5. 仅源数据更新不等于线上更新，必须重新发布；没有新增后台自动研究。', '',
 '## 已验证与未完成','',
 '- 已验证：大图、组合筛选、空态清除、原图放大和真实文件下载、原始来源、移动端、隔离单文件、公司登录闸门；线上HTTP200，内容无脚本错误。登录态内容采用受控响应验收，未代用户完成SSO。',
 '- 未完成：缺图记录的原件定位、SS大多数独立外显与完整套装成员图、部分限定投放价格/概率，以及五份不完整VFX的依赖还原。',
 '- 用户尚未定稿；当前为可审阅候选。旧18条种子、旧315图/1434条统计与旧截图保留作历史，不作为当前覆盖。','']
content='\n'.join(lines)
(ART/'外显图库_当前覆盖.md').write_text(content,encoding='utf-8')
(ART/'资源与下载入口.md').write_text(content,encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
