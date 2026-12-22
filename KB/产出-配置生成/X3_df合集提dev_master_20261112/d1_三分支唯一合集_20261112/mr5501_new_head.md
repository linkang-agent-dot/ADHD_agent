## 11-12 21:30 追加（linkang-d1 接手；master 只保留这一条合集）

| # | 内容 | 行 | 原值 → 新值 | 依据 |
|---|---|---|---|---|
| 1 | 丰收神殿主城皮上线日期 | Skin 1025 UnlockDate | 2026-11-06 00:00:00 → 2026-11-13 00:00:00 | 审查 A④，用户 21:30 同意 |
| 2 | 每日充值第 2 档勋章 | Reward 16120300（RewardID 67130，1243 黑五纪念勋章） | 1500 → 500 | 审查 B⑤，用户「给500吧」 |
| 3 | 大富翁 P4 罗盘回收 | ActvOnline 102818 ItemRecycle | `1057,4200100\|1058,4200101\|1202,82062012` → `1057,2100\|1058,2100\|1202,82062012` | 审查 B⑥，用户「罗盘改 1 钻没问题」；1202 不动 |
| 4 | 巡航集市 P1 补福箱钥匙 | ActvExchange 新行 135815 | `135815 1358 1 1242 黑五钥匙 1 1202 160 30 996` | 审查 B⑧；价格照万圣 P1 先例 135309，用户已点头 |
| 5 | 巡航集市 P4 补老虎机币 | ActvExchange 新行 136115 | `136115 1361 1 3791001 星璃老虎机币 1 1202 160 30 996` | 同上；P2/P3 不加（用户定） |
| 6 | 活动中心直达页签选中态 | UIActvMainPanel / ButtonGroupController | 新增 RestoreSelectWithoutNotify，直达窗口打开后选中态还给原页签 | linkang-07 d49848c2bea（!5483 复核四6） |
| 7 | 俱乐部 QTE 重复点错位 + 福箱互动预览屏蔽 iOS 审核服 | UIHeroClub.Qte / UIActvCrafting.InteractPreview | +9/-1 | e9 24b6e246efb（!5483 复核四5/四7） |

- 集卡册自动直达 guard（原 !5508）已由 6d 在 51a1c0aea1b 并入，本次与 #6 同函数，已核只有一份 guard、不重复。
- 062bd533aae（每日豪礼第 2 档 / 紫金宝箱 180200）**内容已在 master**（逐行核：ActvKvkTask 121~123、ActvOnline 103911/103912/100653~656、Reward 83 行、Item 180200、DK/图标/图集/白名单都与 df 现版本一致），本单只改 #2 的数值，不重复搬行。
- 1~5 是 tsv，按行精确改（断言旧值）；6、7 是 CS，用 cherry-pick（tsv 一律不用 cherry-pick）。

### 验证
- 本地 ExportTable（worktree `C:\x3p-wt-d1-5501-master`，X3_CLIENT_ROOT=该 worktree/client）：exit 0，InputPath 指向本 worktree；`protoc 编译成功` / `generate localization bytes success.` / `MD5 values generated` 都有，0 Exception/Traceback。
- 离线全量编译（x3_client_offline_compile.py，7599 源 / 343 引用）：exit 0，0 错误，305 警告。日志 `D:\X3Compile\d1_5501_master\client_compile.log`。
- `git merge-tree` 对最新 origin/master：无冲突。
- 未实机（用户 11-12 免实机）。

### 发布方式
- 服务端：只改配置表，导表后热更配置；未改服务端代码。
- 客户端：3 个 CS 改动（6/7 和 guard）要跟 DLC 发；Skin 1025 日期也要跟 DLC 发才对玩家生效。
- 协议 / MESSAGE_VERSION：未改。

---

