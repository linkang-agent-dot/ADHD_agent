---
name: reference-memory-index-p2x2
description: P2/X2 专用 memory 指针二级索引（主索引只留一行入口）
metadata:
  type: reference
---

# P2 / X2 专用指针索引

> 2026-09-22 从 MEMORY.md 主索引下沉到这里（主索引撑到 99% 上限）。钩子原文保留，没有删任何条目。
> 指针缩写：**R:**=reference_ **F:**=feedback_ **P:**=project_ **W:**=workflow_，补 `.md` 即 memory 目录下的文件名。

- X2占星节回归=P:x2_star_festival_2026_report · X2两节日开局窗口对比=R:x2_festival_compare_method
- P2机甲抽奖改版回归=P:p2_mecha_gacha_revamp_regression — 拉深成功拉宽失败;数仓走asset+order
- P2主城皮肤+61款图库=R:p2_city_skin_assets — ⚠️真源=bugfix分支;FBX渲染=`skills\blender-fbx-render\`
- X2室内家具=R:x2_indoor_furniture_assets · X2主城皮肤换皮=R:x2_city_skin_chain · X2 banner直出=R:x2_operation_banner(走路径非DK)
- X2强消耗客户端速查=KB\方法论\活动程序开发\X2_强消耗扭蛋机_协议与配置规格.md — 皮在prefab静态+rank硬编码 · X2节日Prefab全景地图=`KB\方法论\X2_节日活动Prefab地图.html` — 找节日界面先开这个
- X2收入日监控=R:x2_festival_monitor · 周卡7次核查=R:x2_weekly_card_datain_query · 挖矿漏斗模板=R:mining_funnel_template · BINGO卡包日志=R:bingo_asset_logging
- X2节日上线表=W:x2_festival_launch_table · Unity图标提取归档=W:unity_icon_extraction · X2 IAP→主数据=R:iap_sync_to_master
- X2通行证复用id限购=F:x2_pass_reuse_limit_trap · X2导表别过度验证=F:x2_import_dont_oververify · X2合并两节日分支=F:x2_merge_driver_drops_remote · 手改X2 i18n tsv=F:x2_i18n_tsv_handedit
- P2养成线=R:p2_progression_kb · X2养成线=R:x2_progression_kb · P2付费深度=R:p2_depth_lessons_for_x3 · X2服务器schema=R:x2_server_schema_lookup · X2挖矿掉落=R:x2_metro_minigame_rock_drop
- P2导表=W:p2_table_import · X2导表=W:x2_table_import · 只导第一个页签=F:table_export_first_tab_only

## 2026-09-23 从 MEMORY.md 主索引下沉
- P2服务端代码仓p2/gs(Go,id1527,bugfix)=R:p2_gs_repo — 远程API搜码,搜中文注释最准;运动会=union_competition/uc
- P2 2026黑五(丰收节)付费效果+ARPC×R级+整体营收+新形式=`KB\产出-数据分析\P2_2026黑五_付费效果_开局14天_20261203.md` — 工具 `p2_festival_overall.py`(整节/模块) + `p2_festival_rtier_arpc.py`(ARPC×R级,节前90天付费分层) + `p2_actv_exchange_out.py`(活动商店实际换走什么,别信本地配置);认新形式=dim_iap首卖日 + `p2_gs_code.py file gdconf/def_activity_base.go`(活动ID注释) + 各新模块 `hot_usecase.go` 头注释
