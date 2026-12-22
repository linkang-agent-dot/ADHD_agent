from pathlib import Path
import json,hashlib
R=Path(__file__).parent;P=R.parents[1];entry=P/'index.html';sha=hashlib.sha256(entry.read_bytes()).hexdigest();flow=json.loads((R/'results.json').read_text(encoding='utf-8'));assert flow['html_sha256']==sha
sets=['x3-checks','boundary-results','piggy-checks','review-fix-checks'];counts={k:len(json.loads((R/(k+'.json')).read_text(encoding='utf-8'))['checks'])for k in sets};count=sum(counts.values())+len(flow['checks']);video=json.loads((R/'video-review-data.json').read_text(encoding='utf-8'));times=[]
for f in flow['flows']:
 flight=next(e['video_seconds']for e in f['basket_events']if e['event']=='flight');land=next(e['video_seconds']for e in f['basket_events']if e['event']=='land');shown=next(e['video_seconds']for e in f['harvest_events']if e['event']=='shown');times.append(f"| {f['cast']} | {'传奇首获NEW' if f['quality']==4 else '普通首获NEW'if f['cast']==1 else '普通复获'} | {flight:.3f}s | {land:.3f}s | {shown:.3f}s |")
view_times='\n'.join(f"| {x['view']} | {x['video_seconds']:.3f}s |"for x in flow['subviews'])
rows=[
 ('存钱罐','无价签/切档、永久一次','Activity/UIMonopolyPigBanck；OrderRule PIGGY_TIER；Pack4903120–122','正式A猪+底座、60/120/180共享进度、完整道具/价格、每日一次与买后UTC0重置','piggy'),
 ('世界排行','通用五行、共用日榜分数','X3现役同类排行组件；FishingGameNavigation.ShowOverallRank；Rank2086','原生页签/奖牌/头像/自己行、10000门槛、实际奖励档；本地样例榜','world'),
 ('每日排行/排名奖励','无奖励页/独立日分','FishingGame/FishingWeightRank；Rank2087起 DAILY_POINT','独立日分、1200门槛、按RankSlotBegin排序、无当日配置显示结束态','daily'),
 ('鱼竿礼包','退役模板/无确认','Recharge/UICombinationPack，ChainPack960 mode5','原生三列4903086/87/88+全购4903089、顺序解锁/全购互斥/售罄关闭/单买确认','rod'),
 ('成就礼包','七档硬写数值','Activity/UIMonopolyAchievementPkg.FishingGame','十包真实配置、等级阈值、价签/道具/锁态/已购；Lv8新增两包按奖励命名','achievement'),
 ('补饵礼包','50/100饵简化包','Package/UIPackCommonPop；当期绑定4903077–84','实际八包、分页/价签/内容/限次；4903081限购10次','baitpacks'),
 ('额外目标','固定序列/下竿刷新/只奖3饵','FishingGameRules.cs184–209；Catch.cs198–224；OrderRule','两层权重、已解锁池、三种不重复；当批立即换组、余鱼进入新组；配置鱼币奖/同额计榜/不重发','target-refresh'),
 ('等级/解锁','每级固定20','ActvFishingGameLevel，UIActivityFishGame','0/20/70/170/320/520/820/1320统一经验；正常出鱼也限制解锁池，GM品质演示可豁免','main'),
 ('图鉴入口','旧蓝书/无底框字样','f6 UIActivityFishGame/BtnBook：atlas-icon.png+DeckBacking+Text','同图同框及相对比例/图鉴字样；保留V7构图锚点(500,700)，不是f6整列坐标照搬','main'),
 ('图鉴/首获/里程碑','书页烘入固定重量','FishingGame/UiFishingAtlas；原生整页/数据模块','保留原子书页；完整右页位图重绑真实描述/个人纪录/同源世界示例；首获/里程碑读配置并防重','book'),
 ('鱼篓','四列无详情','FishingGame/UIFishBasket；FishingGameFishGrid三列','三列鱼卡+选中详情/数量/描述，空/满态；场景鱼篓坐标保持批准值','basket'),
 ('选鱼','32种全部可选','FishingGame/UiFishSelect.cs45–51','已发现且解锁优先；1海螺首次选择、替换免费；缺海螺/未解锁不可选','select'),
 ('鱼类纪录','两行固定3.425kg','FishingGame/UiFishWeightRank；原生书页WeightInfo','和书页共用个人重量/世界示例；奖牌/玩家/联盟/捕获时间/重量行，本地模拟','record'),
 ('活动规则','旧通用木框','Public/UIRuleDesc／UiActivityCommonRules；RuleTips45002','原生标题/关闭/滚动正文；源规则仍含退役订单/双渔场说明，列上游文案待更新','info'),
 ('道具预览','缺真实道具详情','Common/UIBubbleTip，ItemUnitView.ShowTips','实际道具格可点开名称/描述并返回原窗；Text_/TXT_/LC_与合并键均解析','itemtips'),
 ('购买确认','直接购买','UICombinationPack.cs187–196→UIHelper.MsgBox→Map/UIConfirmPopup','失去全购资格前才确认，取消无变化，确认仅发一次','confirm'),
 ('收获/升级/世界纪录','缺升级/世界纪录','用户认可after.png；UiFishingResult/UiFishGet','普通/传奇/个人NEW保留；目标奖为实际鱼币；新增升级四鱼与世界纪录GM分支','levelup')]
table=['# 子界面对齐总表','', '还原度基准：用户认可的选美原型。所有左侧对比图标为“X3同类组件参考”，不是Unity实机运行截图。正式三档钓鱼客户端UI尚未做；没有把旧4903076单档或反射piggy_mock当成基准。','','| 子界面 | 原问题 | X3真源/参照 | 本轮改法 | 状态 / 对比 |','|---|---|---|---|---|']
for name,problem,source,change,key in rows:
 image=key if (R/('compare-native-'+key+'.jpg')).exists()else 'piggy'if key=='target-refresh'else None
 link=f'[组件参照vs网页](compare-native-{image}.jpg)'if image else '[主界面对比](compare-before-after-main.jpg)'
 table.append(f'| {name} | {problem} | {source} | {change} | 已实现并自验；{link} |')
table+=['','具体冻结提交/路径/节点/物理行：source-index.json、layouts.json、config-proof.json；无真机截图的部分不冒称Unity像素级验收。','','规则45002文案落后代码属于已发现的上游内容问题，当前保留真源；其余是本地原型状态，未接真实付款或服务器排行。']
(R/'子界面对齐总表.md').write_text('\n'.join(table)+'\n',encoding='utf-8')
text=f'''# 钓鱼大师子界面对齐交付

当前单文件 [index.html](../../index.html)，{entry.stat().st_size:,}字节，SHA256 `{sha}`。仅展示钓鱼大师；隐藏鱼币兑换、钓鱼战令、每日补给、钓鱼拼图入口，源码/素材保留。

本轮按用户认可选美原型的X3原生组件还原度实现；16张[现役同类组件参考vs网页并排图](comparison-index.json)，以及[逐界面差异/真源/改法表](子界面对齐总表.md)。对照左侧是X3同类组件参考或冻结prefab依据，不是钓鱼Unity运行截图。A猪、批准after结算、V7d和甲板鱼篓均保留。

存钱罐三档已定，客户端三档UI待做，网页按三档实现：60/120/180；4903120/21/22；价格$19.99/$49.99/$99.99；共享进度，每档每日一次；买过任一档后的下个UTC0清进度，没买一直保留。未满/可购/已购全状态见piggy-tier1/2/3-*.png。

## 连续干净录屏

`{flow['video']}`

{video['duration']:.2f}秒，720×1280，25fps；普通2竿+传奇1竿连续，随后打开全部子界面，并走一条实际跳过动画结算→目标即时刷新→世界纪录GM示例→等级解锁。没有右侧说明/GM/同步点；只裁启动准备段，没有拼接钓鱼步骤。全片解码exit0，28个时间点抽帧自看，见[最终录屏联系图](final-video-contact.jpg)。

| 竿 | 演示 | UI鱼起飞 | 落篓 | 结算出现 |
|---|---|---:|---:|---:|
{chr(10).join(times)}

| 子界面/状态 | 开始时间 |
|---|---:|
{view_times}

目标集齐与换组实际时刻见results.json内x3_events；target-before/target-after是界面可见的前后时刻。目标奖为本轮实际鱼币，十连按鱼逐条结算，剩余鱼继续计新组。

## 验证与审阅

本轮{count}项检查：子界面84、结算边界41、猪21、Claude问题专项{counts['review-fix-checks']}、连续流程81；额外完成独立复制单HTML渲染，无外部资源请求。所有JSON与录屏绑定同一HTML指纹；final-run.json、final-validation.json、results.json为机器证据。

真实Claude首次审阅见../../claude-review/review-x3-subviews.md：无P0，发现的五项功能P1及证据一致性问题已修复；复审见../../claude-review/review-x3-subviews-final.md（生成后以其结果为准，未生成不代表通过）。GUI账本gui-evidence.json须finish/complete通过后才收口。

## 剩余清单

| 项 | 状态 | 还差什么 | 预计多久 | 卡在谁 |
|---|---|---|---|---|
| V7d无鱼拉线+图鉴鱼飞篓 | 已完成 | 本轮三竿重新验证，原片字节一致；26/24秒起飞 | 0 | 无 |
| 普通/传奇/首获NEW结算 | 已完成 | 批准样式保持，单/五/十连、奖有无/不重发已验 | 0 | 无 |
| 目标刷新/抽池/奖励/等级 | 已完成 | 按f6规则逐鱼处理，100次抽组/正常出鱼池检查 | 0 | 无 |
| 子界面X3组件/礼包/排行 | 已完成（网页原型） | 16张参考并排；世界榜为同类组件参照，未声明真机像素一致 | 0 | 无 |
| 存钱罐界面/图标 | 已完成（网页三档） | 各档三状态、跨UTC日、正式A图；客户端三档UI后续实现 | 网页0；客户端未估 | 客户端后续复刻 |
| 场景鱼篓 | 已完成 | 地面(474,1000)，182×169、scale1.3，篮口(474,924.7421875) | 0 | 无 |
| 图鉴入口 | 已完成资源/比例对齐 | 保留V7布局(500,700)，没有把f6整条右列坐标移入V7 | 后续若整列同步另估 | 非本轮阻塞 |
| 干净连续录屏 | 已完成 | 三竿+所有子界面+目标/升级/纪录，详见上表 | 0 | 无 |
| 45002规则配置文案 | 没开始（上游内容） | 真源仍提退役订单/双渔场/每日重量；需按现行代码统一客户端/配置文案 | 约0.5–1小时 | 策划/文案与客户端真源 |
| Unity运行截图/接服/真实付款 | 不属当前网页交付 | 当前用本地模拟，未改Unity/配置仓，不能当游戏已进包 | 未估 | 后续Unity复刻 |

已隐藏四活动不进入剩余工时。没有新出媒体、修改c6原片、提交/推送代码或发布demo。本轮没有重做ChromePerformance前后trace，不凭25fps录屏声称整页60fps或等同60fps竞品。

竞品原片仍在 `D:/KB_录屏过程稿/产出-交互原型/X3_2026黑五钓鱼_20261111/v3/competitor-original.mp4`（已核存在）。
'''
(R/'交付与剩余清单.md').write_text(text,encoding='utf-8')
old=P/'README.md';backup=R/'README-before-x3-subviews.md'
if not backup.exists():backup.write_bytes(old.read_bytes())
old.write_text(f'''# 钓鱼大师网页 · 唯一入口

打开 [index.html](index.html)。当前只保留钓鱼大师，图片/字体/视频全内嵌，可单独转发。

最新交付：[子界面对齐、连续录屏、时间点与剩余清单](reports/x3-subviews/交付与剩余清单.md)；[逐界面X3参照/改法](reports/x3-subviews/子界面对齐总表.md)。当前SHA `{sha}`。

保留用户批准的after结算、正式A渔夫猪、V7d无鱼拉线、甲板鱼篓、X3摆钩和0.17秒定稿短溶解。三档猪业务已定，不再等待单/三档确认。

当前唯一源码：revision-v2/native.js、native.css、reward.js、reward_modules.py、x3_views.js、x3_views.css、x3_view_modules.py、x3-model.json、app_v2.html、build_v2.py。构建 `python -X utf8 revision-v2/build_v2.py --only-delivery`。不要从根目录旧build或index-v2.html恢复历史版本。

## 决策与复刻入口

X3子页用选美参考页原生九宫格/标题/关闭/页签/按钮，道具格用冻结DK图和P2Burbank；图鉴/结算仍为整块原子位图，只在完整数据模块里绑定状态。数据真源冻结f6c7136e730，三档猪采用11-10用户已定方案；旧单罐与piggy_mock不是目标基线。

后续Unity复刻先读本轮总表、source-index.json/config-proof.json和inspection.json，再读对应frozen/code，不用猜视觉/业务。换皮只替换正式A图/底座、同名DK切图和配置数据；视频与关键时间、篮口锚点、状态规则属于骨，不能按皮随意改。

FINAL：index.html、reports/x3-subviews及其最新干净MP4。历史：reports/master-only、piggy-native、legend-weather-fix、reward-runtime-v1等仍保留取证，旧指纹/录像不证明当前构建。完整旧README保留于reports/x3-subviews/README-before-x3-subviews.md。
''',encoding='utf-8')
(P/'交接_01a1ca97_20261112.md').write_text(text,encoding='utf-8')
for f in (R.parent/'master-only').glob('大师范围*.md'):
 s=f.read_text(encoding='utf-8');lines=s.splitlines();lines=[('| D16 存钱罐 | 三档已定，客户端UI待做，网页三档已实现并验证 | 60/120/180，4903120/21/22，共享进度/每日一次/买后UTC0清零 | leader18:00＋FishingGameRules145–153＋OrderRule PIGGY_TIER；当前见../x3-subviews/交付与剩余清单.md | 网页0；客户端后续复刻另估 |'if line.startswith('| D16 ')else line)for line in lines];f.write_text('> 本文其余行是此前只读差异快照，当前实现与剩余清单已迁至 [最新交付](../x3-subviews/交付与剩余清单.md)。三档猪业务早已定稿，不再等待选择。\n\n'+'\n'.join(lines)+'\n',encoding='utf-8')
for name in ['在途接管.md','差异清单_待基准确认.md']:
 f=R.parent/'piggy-native'/name
 if f.exists():f.write_text('> 已被18:00派单与本轮实现替代：用户11-10已定三档，旧4903076/反射mock不作基准。网页三档已实现，最新证据见[交付与剩余清单](../x3-subviews/交付与剩余清单.md)。下文仅为历史调查，不是当前阻塞。\n\n'+f.read_text(encoding='utf-8'),encoding='utf-8')
print('Current delivery docs, per-view table, remaining table and cold-start entry updated; historical artifacts retained')
