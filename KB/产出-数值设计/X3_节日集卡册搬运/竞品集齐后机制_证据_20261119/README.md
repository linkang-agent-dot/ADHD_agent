# 竞品“集齐之后”证据入口

用途：支持[逐家调研](../竞品集齐后机制调研_20261119.md)的机制判断，区分完成重开、赛季重置、长期收藏与重复升级。核查2026-11-19；只读gamelab现有产物和公开资料，未下载APK或动游戏配置。

## 关键证据

- Last War：`last_war/all_languages.csv`的`battle_card_collect_info`，明确每赛季重置；`all_languages_hits.json`为缩圈命中。不能把社交相册Album或基因碎片交换当卡册。
- SS：`State_of_Survival/corpus_en_zh.jsonl`的`rules_souvenir_card_des_1~4`；`selected/souvenir_card_collection.csv`中同TypeParam分Rarity1/2/3，是独立目标；`selected/souvenircardmodule.lua:508`按`is_gain`判断已领。没有完成清空的证据，不升级为服务端已验证结论。
- Kingshot：`kinshot/album_hits.json`的`fishing_ui_89`明确图鉴永久保留；`fishing_paid_hits.json`为关联通行证文本。源远端路径在`package_v1.12.11_deliverable_kinshot_lang_entries.json`，v1.12.11是现有快照目录名，不保证现役全服状态。
- P&S：`puzzles_and_survival/selected/treasuercollection.jsonl`的`tipsDescStr`明确同名升级、最低等级取套装等级、余料回收，是养成系统，未证实贴纸册重开。
- WOS：当前gamelab所见规范表及少量德语片段不能完整覆盖Tundra Album，主规则依报告链接的官方Wiki、国服官方FAQ与明确标注的社区补充。不要把Snowbusters除雪关卡重置说成图鉴重置。
- Top War：`projects_index.json`没有明确Top War项目；Top-Force仅为核身份的探索语料，未用于Top War结论。Age of Origins四份字符串未形成目标机制证据，均按未查到。
- Monopoly GO：报告引用2024 Monopoly Games历史规则，20k/25k/30k三档奖励；不把历史3档推广为2026全赛季统一轮数上限。公开URL均在主报告，不储存网页全文。

## 复跑与限制

目录清单均为`*_entries.json`，记录站内源路径及URL；仅使用运行时`GAMELAB_APP_KEY`，不把Key写文件。先列目录和检查数据结构，再按键缩圈下载对应CSV／Lua，禁止把带hash的文件名当功能名、把游戏别名猜成同一项目。大CSV用csv.DictReader，压缩JSON用json.load后筛键，不Get-Content整行回显。

`validate_evidence.py`核对主文前5行、10处本地引用、4家决定性规则与7家覆盖、没有APK；结果`validation.json`为9/9。本轮没有玩家实测或独立来源认证，未找到同事所指具体SLG；该缺口已放主报告首行和末节，不以研究范围内的“未找到”推断“该功能不存在”。

X3限2轮续册是待拍设计建议；未写进游戏代码／配置。后续有游戏名或活动名时，从该活动键、对应组表和领奖函数补证，不必重下安装包或重跑全库。
