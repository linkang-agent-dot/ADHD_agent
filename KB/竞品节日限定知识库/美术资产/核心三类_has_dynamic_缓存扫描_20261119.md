# 核心三类动态判定摘要

当前三类共1407条：动态144、静态62、未确定1201。数量来自现存JSON的records，不沿用旧扫描文字。

来源：[逐条审计JSON](核心三类_has_dynamic_缓存扫描_20261119.json)；SHA256 `f91f19819c9c52ce05426acddf5afaca2afd9ccb444113c558d4355314b8dd0f`。
摘要生成时间：2026-11-19T19:05:46.359343+08:00。本工具只汇总现成判定，不重新扫描原件，不修改JSON、索引或网页。

## 游戏 × ABC

|游戏|类别|条目数|动态（是）|静态（否）|未确定|
|---|---|---:|---:|---:|---:|
|WOS|A 主城皮肤|102|0|0|102|
|WOS|B 行军皮肤|107|0|0|107|
|WOS|C 行军特效|0|0|0|0|
|Last War|A 主城皮肤|354|1|0|353|
|Last War|B 行军皮肤|0|0|0|0|
|Last War|C 行军特效|0|0|0|0|
|Last Z|A 主城皮肤|12|11|0|1|
|Last Z|B 行军皮肤|18|18|0|0|
|Last Z|C 行军特效|0|0|0|0|
|Dark War|A 主城皮肤|33|31|0|2|
|Dark War|B 行军皮肤|35|35|0|0|
|Dark War|C 行军特效|0|0|0|0|
|Last Asylum|A 主城皮肤|13|12|0|1|
|Last Asylum|B 行军皮肤|0|0|0|0|
|Last Asylum|C 行军特效|0|0|0|0|
|P&S|A 主城皮肤|92|29|62|1|
|P&S|B 行军皮肤|66|1|0|65|
|P&S|C 行军特效|17|0|0|17|
|Top Force|A 主城皮肤|7|6|0|1|
|Top Force|B 行军皮肤|0|0|0|0|
|Top Force|C 行军特效|0|0|0|0|
|SS|A 主城皮肤|314|0|0|314|
|SS|B 行军皮肤|237|0|0|237|
|SS|C 行军特效|0|0|0|0|

stats与records一致。

## 判据与负证据范围

动态正证据仅在原记录的source_scope内成立，不自动代表完整周期GIF已交付或当前线上表现已验证。静态必须有负证据；未确定不等于静态。条目数也不等同于去重后的物理外观数。

positive_evidence与negative_evidence分栏保留；后续合并的原范围及冲突见dynamic_audit.scope、city_source_packet_reviews与city_source_packet_conflicts。已有异范围证据不因后来记录而静默覆盖。

|游戏|静态条目数|source_scope（原证据范围）|原来源|SHA256|
|---|---:|---|---|---|
|P&S|62|普通等级、日间、未装备独立主城特效的主城皮肤本体；非原客户端录像或线上生效证明。|[e9c0796d171e5e240a5d75b86e0e545b.assetbundles](D:/gamelab_cache/skin_catalog_8games_20261117/puzzles_and_survival/march_motion/source/e9c0796d171e5e240a5d75b86e0e545b.assetbundles)|`f28e4f3771b4b6e8c17b77c81b7412402bf813b9ba2ce4afdb629ab1284211cc`|

负证据原文排除范围：

- 夜间worldLamp单Sprite层
- 独立castleAtmosphereBaseId商品/特效
- 通用迁城TweenPosition，不当待机动态

现存scope冲突记录：0条（直接汇总原JSON，不在摘要中裁决）。

## 来源registry与合并入口

- [city_source_packet_source_registry](核心三类_has_dynamic_缓存扫描_20261119.json)：260个来源引用，完整文件/成员路径及SHA在该JSON字段；本工具不重取源、不重验外部文件。
- [原扫描sources](核心三类_has_dynamic_缓存扫描_20261119.json)：15条；与后续registry并存。
- [原索引入口](八款游戏皮肤索引.json)；审计记载索引SHA `2ee01e5ed803478b255c47ca109ca15048f718ce8944a0a2d15ac7a89c417f25`。
- [首批候选合同](主城皮肤_候选合同_20261119.json)；SHA `ef14b2a718e482db2d94a4daff0b4a11c4a8a1f784874a514417fe727378c7a8`。
- [第2轮合并来源](主城皮肤_批次_20261119/主城判定总账_第2轮.json)：该轮动态88、静态62、未确定777；SHA `7581efb777d87c5807bb955258aa8d3de7a8800eff02671213af156463e6b29a`。
- [第3轮合并来源](主城皮肤_批次_20261119/主城判定总账_第3轮.json)：该轮动态90、静态62、未确定775；SHA `0a9a74a6ab9a3de496886d6a42e01f28c5efd8c3ab04e845d494f0aabceb376d`。

各轮数量是历史来源快照，不重复累加。后续原run/GPU或其他正证据以本摘要顶部及游戏×ABC表中的当前records统计为准。
