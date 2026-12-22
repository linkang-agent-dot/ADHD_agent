## 11-12 21:30 追加（linkang-d1 接手；dev 只保留这一条合集）

| # | 内容 | 行 | 原值 → 新值 | 依据 |
|---|---|---|---|---|
| 1 | 丰收神殿主城皮上线日期 | Skin 1025 UnlockDate | 2026-11-06 00:00:00 → 2026-11-13 00:00:00 | 审查 A④，用户 21:30 同意 |
| 2 | 每日充值第 2 档勋章 | Reward 16120300（RewardID 67130，1243 黑五纪念勋章） | 1500 → 500 | 审查 B⑤，用户「给500吧」 |
| 3 | 大富翁 P4 罗盘回收 | ActvOnline 102818 ItemRecycle | `1057,4200100\|1058,4200101\|1202,82062012` → `1057,2100\|1058,2100\|1202,82062012` | 审查 B⑥，用户「罗盘改 1 钻没问题」；1202 不动 |
| 4 | 巡航集市 P1 补福箱钥匙 | ActvExchange 新行 135815 | `135815 1358 1 1242 黑五钥匙 1 1202 160 30 996` | 审查 B⑧；价格照万圣 P1 先例 135309，用户已点头 |
| 5 | 巡航集市 P4 补老虎机币 | ActvExchange 新行 136115 | `136115 1361 1 3791001 星璃老虎机币 1 1202 160 30 996` | 同上；P2/P3 不加（用户定） |
| 6 | 活动中心直达页签选中态 | UIActvMainPanel / ButtonGroupController | 新增 RestoreSelectWithoutNotify，直达窗口打开后选中态还给原页签 | linkang-07 317c99803e0（!5483 复核四6） |
| 7 | 俱乐部 QTE 重复点错位 + 福箱互动预览屏蔽 iOS 审核服 | UIHeroClub.Qte / UIActvCrafting.InteractPreview | +9/-1 | e9 660e18971fc（!5483 复核四5/四7） |

- 6d 在 2eac433d036 已和 dev e3ebec10c4d 做完三方合并，并入集卡册自动直达 guard（原 !5507）和 100657 / 101920 两格图标（bf_icon_3 → bf_icon_1）。guard 和 #6 在同一个函数里，已核只有一份。
- 原合集的内容早已随 master → dev 回流进 dev（3e4031ccbe0），逐 key / 逐行核对过：Item 和 Text 里本分支的改动在 dev 上都已存在。
- Text__Text.tsv：6d 合并时带回了本分支旧的行打包（149 行原始差异）。逐 key 核对内容和 dev 0 差异，本单把这张表取回 origin/dev 的版本，避免把 dev 的行打包和列数改回旧的。
- 本单相对 dev 只改这些行：ActvExchange 135815/136115、ActvOnline 100657/102818、ItemObtain 101920、Reward 16120300、Skin 1025，再加 4 个 CS 文件。
- 062bd533aae（每日豪礼第 2 档 / 紫金宝箱 180200）的内容已在 dev，不重复搬，只改 #2 的数值。
- 1~5 是 tsv，按行精确改（断言旧值）；6、7 是 CS，用 cherry-pick（tsv 一律不 cherry-pick）。

### 验证
- 本地 ExportTable（worktree `C:\x3p-wt-d1-5490-dev`，X3_CLIENT_ROOT=该 worktree/client）：exit 0，InputPath 指向本 worktree；`protoc 编译成功` / `generate localization bytes success.` / `MD5 values generated` 都有，0 Exception/Traceback。
- 离线全量编译（7601 源 / 343 引用）：exit 0，0 错误，305 警告。日志 `D:\X3Compile\d1_dev\client_compile.log`。
- `git merge-tree` 对最新 origin/dev（ad95e9c2214）：无冲突。
- 未实机（用户 11-12 免实机）。

### 发布方式
- 服务端：只改配置表，导表后热更配置；未改服务端代码。
- 客户端：CS 改动要跟 DLC 发。
- 协议 / MESSAGE_VERSION：未改。

---

