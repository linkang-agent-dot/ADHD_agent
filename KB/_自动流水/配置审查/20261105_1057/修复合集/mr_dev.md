## 本周配置审查（20261105_1057）修复合集 · dev（与 dev_festival 合集同步）

审查报告：`KB\_自动流水\配置审查\20261105_1057\审查报告.md`；改动脚本：同目录 `修复合集\batch_fix.py`（每处先断言旧值再改）。
「待用户拍板」的各项，用户 11-05 经 leader 已定，本 MR 照定的口径改。

### 提交 1 · R7（precheck-list-042）：df 上深渊探宝 / 深渊加冕的改动同步到 dev
dev 原来缺 df 的 7 个提交，所以 #5（规则说明残留「海底探秘」）和 R5（挖孔回收）在 dev 上其实都没修。按行搬到 dev，不是 cherry-pick：
- b2a628401f9：40021 / 40022 独立规则说明、回收、获取途径修正、海底探秘残留清理
- ec7ad2c869c
- 8fe4be1bb77：子活动打捞铲回收
- f81049e1c99：GroupSchedule 10808 把 101048 绑到 108502、组 168 排序去重
- feb04194b29：打捞币改为换冒险阅历 R850310
- 86fee131ac5：宝箱包 2108501 下架，并移出 14 行累充白名单
- effd899568a：深渊加冕 106031 七档门槛、1057 获取途径指向黑五大富翁

校验：
- 搬之前：这串提交改到的 73 个键，dev 现值都等于改前基线（0 处不一致）。
- 搬之后：worktree 里这 73 个键的值都等于 df 上这串提交改完的结果（0 处不一致）。
- 85f2ecd1964 被 36be7ab4af2 回滚，两笔净改动为 0，没有搬。
- 校验脚本：`修复合集\chain_check.py` / `chain_verify.py`。

### 提交 2 · 修复（与 df 合集逐项相同，#1 除外）
| 审查条目 | 改了什么 | 依据 |
|---|---|---|
| #2（must-check-131） | HeroClubInteract 行 47（艾琳娜 1047）WhisperUnlockItem / IntimateUnlockItem：0 → 1230 | 同类行 42（夜玫瑰）、44（星璃）都是 1230/1230 |
| #4（must-check-033） | HeroSkin 100801 / 100802 / 100803 的 DK_Model：空 → DK_Role_Gem | 客户端读到空串不回退（FurnitureComp.cs:208、FurnitureHeroShow.cs:177、FishingMgr.cs:233），家具展示台、英雄展示界面、钓鱼木筏上会看不到英雄；照同英雄 100804 填本体模型 |
| #6（must-check-031 / bug-index-005 / bug-lib-009 / bug-index-023） | 新增 ItemObtain 101914（→ 珍宝集市 101357）、101915（→ 福箱 101047）、101916（→ P2 集市 101359）；Item 1230 的 ObtainID 101132 → 101914，5304702 空 → 101915，5300901 100365 → 101916 且 ObtainTips 改「通过活动获取」 | 16 语复用现有 key 的译文（Text 首列追加 key），不新增翻译。三个 ID 在各分支都没被占用 |
| #7（must-check-042） | Text `TXT_ActvOnline_ActvDesc_103911` 16 语：「任意礼包」→「任意 $4.99 及以上价位的礼包」 | 门槛是 ActvKvkTask 112 价位档 105，与 103912 相同 |
| #8（bug-index-175） | ActvOnline 106150 OpenReq：空 → `{"Op":"ge","Typ":"has_mecha","Val":1}` | 只对拥有海妖的玩家开，照 107021~107024 |
| #10（bug-lib-012） | TimeCycle 1519 StartTime：2026-11-20 → 2026-11-27 00:00:00，持续 7 天不变 | 用户 11-05 定：对齐 105609 拜访礼包 11-27~12-03 |
| #11（PC-027） | ActvOnline 109401 CalendarBg：空 → DK_img_calendar_arrow_4 | 照 109301 |
| #12（must-check-105） | Text 繁中 zh 列 6 行：爲 → 為，啓 → 啟，着 → 著 | |
| R6（must-check-124 / -129） | 下架四期巡航集市的能量铲行：135809 / 135909 / 136009 / 136109 | 用户 11-05：只保留集市窗口完全落在挖孔 11-20~26 内的。四期分别是 P1 11-13~17、P2 11-18~22、P3 11-23~27、P4 11-28~12-03，没有一期完全落在挖孔窗口内 ⇒ 四期都下架，照万圣 !4146 |

### 不在本合集
- #1：dev 已由 !5128 修过。
- #3（HeroSkin ShowReq）：单独分支，开节当天再合。
- R4（福箱结束后还在投钥匙）：方案待用户定。
- #9 提单表改的是 KB 文档，不进 MR。

### 验证
- 本地 ExportTable：worktree `C:\x3p-wt-bf-shopskin-dev-20261105`（设了 X3_CLIENT_ROOT=<wt>/client），exit 0，零 Exception，localization bytes 和 MD5 都已生成。
- 不设 X3_CLIENT_ROOT 的话，DK 校验会去读主仓客户端（那里停在别的分支），报卡 111 的 DK 缺失，与本 MR 无关。
- 提交 2 只删了 ActvExchange 的 4 行，正好是计划下架的能量铲行，没有多删其他行。
- dev_festival 合集：见对侧 MR。
