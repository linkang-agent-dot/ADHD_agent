# 黑五三分支「唯一合集」收尾（linkang-d1，2026-11-12 21:30 起）

用户令：「所有 MR 汇总，最后一个分支只保留一条」。leader=linkang-64，d1 是三条的最终 owner。

| 分支 | 唯一 MR | 源分支 | 起点（前任 tip） | d1 推后 tip | 状态 |
|---|---|---|---|---|---|
| master | !5501 | feature/bf-privskin-icon-dk-master-20261112 | 51a1c0aea1b（6d） | ba0af6f6f4a | mergeable，AI ✅ 无问题（note 892921），等 Maintainer 合 |
| dev | !5490 | feature/bf-df-sync-dev-20261112 | 2eac433d036（6d 三方合并） | 59c3a6c7de0 | mergeable，AI ✅ 无问题（note 892953），等 Maintainer 合 |
| dev_festival | !5509 | fix/5483-review-bugs-df-20261112 | 587a472047c（07） | a2e947fdc4d | mergeable，AI ✅ 无问题（note 892954），leader 合 |

## 每条合集里有什么
- 三分支同值改值（tsv，`bf_edits.py` 按 ID 改单元格、断言旧值、保留原字节）：
  - Skin 1025 UnlockDate 11-06 → 11-13（审查 A④）
  - Reward 16120300（R67130）黑五纪念勋章 1500 → 500（每日充值第 2 档，B⑤）
  - ActvOnline 102818 ItemRecycle → `1057,2100|1058,2100|1202,82062012`（B⑥，用户「罗盘改 1 钻没问题」，1057 也改）
  - ActvExchange 新增 135815（1358 P1 卖 1242 黑五钥匙）、136115（1361 P4 卖 3791001 星璃老虎机币），都是 160×1202、限购 30、Sort 996
- master / dev 另加 CS（cherry-pick，只 CS）：07 直达页签选中态（d49848c2bea / 317c99803e0）、e9 QTE + 福箱 iOS 审核服（24b6e246efb / 660e18971fc）；guard（!5507/!5508）由 6d 已并入，只保留一份。df 的 CS 原本就在 !5509 里。

## 决策记录（为什么这么做 + 否决的方案）
- **集市只在 P1、P4 补**：用户 21:5x 定。大富翁改 11-16 开，P1 窗口在福箱期内、P4 在老虎机期内；P2/P3 不加（d1 最初提的 135915 作废）。价格照万圣 P1 先例 135309（160×1202/限购 30），用户点头。
- **062bd533aae（每日豪礼/紫金宝箱）没搬**：提交号不在 master/dev，但逐行核对内容已在，而且和 df 现版本一致（比 062bd 原版新）。搬了反而会把旧版描述行覆盖回去。只改第 2 档数值。
- **dev 的 Text 表取 origin/dev 版本**：6d 的三方合并带回了 !5490 旧的行打包（149 行原始差异）；逐 key 比内容 0 差异，所以直接取 dev 版本，避免回退 dev 的行打包和列数。被否方案：保留合并结果（内容相同，但会改动 dev 的行格式，还会多一列空 tab 不一致）。
- **!5490 冲突怎么解**：dev 已经通过 master→dev 回流（3e4031ccbe0）拿到原合集全部内容，所以不重放旧内容，只在 6d 的合并之上追加新项。没有 force push，也没开新 MR。
- **103912 描述没写第 2 档勋章**：别人在 df 上有意删的，三分支一致，d1 没动，已请 leader 问用户。

## 验证（每条都做了）
本地 ExportTable 在各自 worktree（X3_CLIENT_ROOT=worktree/client）exit 0，三个成功签名都在；离线全量编译 0 错误；对最新目标分支 merge-tree 无冲突。用户 11-12 免实机。

## worktree（C 盘，收尾后列清单给用户确认再删）
`C:\x3p-wt-d1-5501-master` / `C:\x3p-wt-d1-5490-dev` / `C:\x3p-wt-d1-5509-df`；编译输出 `D:\X3Compile\d1_*`。

## 文件
- `bf_edits.py`：三分支同值改值脚本（幂等，重跑会跳过已改的项）
- `mr5501_new_head.md` / `mr5490_new_head.md` / `mr5509_new_head.md`：各 MR 描述的追加段
