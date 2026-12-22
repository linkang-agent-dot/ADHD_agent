## 11-12 21:30 追加改值（linkang-d1 接手；dev_festival 只保留这一条合集）

| # | 内容 | 行 | 原值 → 新值 | 依据 |
|---|---|---|---|---|
| 1 | 丰收神殿主城皮上线日期 | Skin 1025 UnlockDate | 2026-11-06 00:00:00 → 2026-11-13 00:00:00 | 审查 A④，用户 21:30 同意 |
| 2 | 每日充值第 2 档勋章 | Reward 16120300（RewardID 67130，1243 黑五纪念勋章） | 1500 → 500 | 审查 B⑤，用户「给500吧」 |
| 3 | 大富翁 P4 罗盘回收 | ActvOnline 102818 ItemRecycle | `1057,4200100\|1058,4200101\|1202,82062012` → `1057,2100\|1058,2100\|1202,82062012` | 审查 B⑥，用户「罗盘改 1 钻没问题」；1202 不动 |
| 4 | 巡航集市 P1 补福箱钥匙 | ActvExchange 新行 135815 | `135815 1358 1 1242 黑五钥匙 1 1202 160 30 996` | 审查 B⑧；价格照万圣 P1 先例 135309，用户已点头 |
| 5 | 巡航集市 P4 补老虎机币 | ActvExchange 新行 136115 | `136115 1361 1 3791001 星璃老虎机币 1 1202 160 30 996` | 同上；P2/P3 不加（用户定） |

- 这几项和 dev !5490 / master !5501 三分支同值。Codex 6d 的 df 改值分支没交，本单由 d1 直接改，不会和 6d 重复。
- 本单原有内容不变：07 的 29a36c4afb6（直达页签选中态）+ 587a472047c（QTE + 福箱 iOS 审核服）。
- tsv 按行精确改（断言旧值），不 cherry-pick。

### 验证
- 本地 ExportTable（worktree `C:\x3p-wt-d1-5509-df`，X3_CLIENT_ROOT=该 worktree/client）：exit 0，InputPath 指向本 worktree；`protoc 编译成功` / `generate localization bytes success.` / `MD5 values generated` 都有，0 Exception/Traceback。
- 离线全量编译（7613 源 / 343 引用）：exit 0，0 错误，305 警告。日志 `D:\X3Compile\d1_df\client_compile.log`。
- `git merge-tree` 对最新 origin/dev_festival（7f223dda126）：无冲突。

---

