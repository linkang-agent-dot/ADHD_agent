# 钓鱼 3749 界面效果图 v2.3（2026-11-10）

- **FINAL 交付**：`钓鱼3749_界面效果图_v2.3_20261110.html`（单文件自包含：底板 A3/A1/A2 对比 + 新底板原图 + 带批注 + 代码阶段文案交接）
- 复跑：`python -X utf8 build_v23.py && python -X utf8 build_html.py`（import v2.2 / v2.1 / v2 脚本）
- 用户选定 v2.2 的 A（横条放顶部）后改 5 处：
  1. 横条底板：**A3【推荐】** AI 新绘（`board_ai/FishingGame_frame_goal_strip_clean.png`，1984×592 透明底，四角绳结 + 金边 + 木纹内框 + 深藏青海图底）；A1 远航赛奖励行实机裁片；A2 钓鱼创纪录卡实机裁片
  2. 「本轮目标鱼」→「额外收集目标」
  3. 去掉「1/3」计数
  4. 成就礼包 / 升级鱼竿 下移到右下和「选鱼」成一列（现役侧边圆钮圆形遮罩取本体，放大 1.15）
  5. 「精品鱼竿特卖」→「升级鱼竿」
- **A3 底板出图链路**（x3-media task `20261110-102914-db3a`，gpt，3:1）：参考图在 `board_ai/refs/`（远航赛奖励页 / 钓鱼创纪录卡 / X3 列表底板）→ 绿幕实底出两张，选 alt1（罗盘在左上，不压目标鱼格）→ `KB/产出-本地化与美术/X3/远航赛_任务框去角花_20261021/AI重出/chroma_cut.py` 确定性抠图（实底板不用 remove_background）→ `x3-media/scripts/despill_alpha.py` 去绿边（绿超出量 2.6）
- 用户确认 A3 后：该图作正式资源走 DK 落库（x3-dk-register），九宫格参考：拉成横条时四角保留约 70/216 高度比例
- 文案交接（代码阶段）：额外收集目标 = 新建 key `Text_FishingGame_EVENT_actv_fishing_extra_target_title`（旧 target_title 带 {0}/{1} 保留）；升级鱼竿 = 改原 key `Text_FishingGame_EVENT_actv_fishing_rod_pkg_title` 与 `Text_FishingGame_IAP_actv_fishing_rod_pkg_title|TXT_ChainPack_Name_960` 两行 16 语言 + ChainPack 960 备注 + `UIActivityFishGame.ActivityLayout.cs:52` 中文分行逻辑
- v2 / v2.1 / v2.2 文件未改动
