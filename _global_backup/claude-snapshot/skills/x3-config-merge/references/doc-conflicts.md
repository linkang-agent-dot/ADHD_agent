# memory / CLAUDE.md 与官方合并文档说法冲突清单（2026-09-23 核）

规则：**以官方 `x3_skill_merge.md` / `x3_skill_conflict.md` 为准**；官方没覆盖、但 memory 有实证事故的，作为附加检查叠加，不推翻官方。

| # | 官方说法 | memory / CLAUDE.md 说法 | 本 skill 取法 |
|---|---|---|---|
| 1 | 一节「前置同步失败」：checkout 被挡就 `git stash -u`，合完 `git stash pop`；conflict 九节「先 git stash 备份」 | branch_strategy「stash pop 在 tsv 仓里也会静默吞行」（09-15 实证吞 1 行 i18n） | 从官方；但默认在 sparse worktree 里合，主仓不需要 stash。非 stash 不可时 pop 后逐表 grep 自己的行 + numstat 对账 |
| 2 | 一节「干净合并直接 push，不再问」 | 官方文件头 2026-09-18 迁移提示：gdconfig 并入 x3-project，配置走 MR；x3-config-mr：dev/qa/master 只能到 `can_be_merged` | 以迁移提示为准：本 skill 不 push，合并提交就绪后交 x3-config-mr |
| 3 | 一节「行序策略」：REMOTE 新增行用锚点法插入（`ConstCfg` 例外追加末尾） | conflict_audit ⑬（06-30）：driver 新增行一律堆到末尾，要自己做行序后处理 | 从官方（⑬ 是锚点法上线前的旧行为）；只在合完行序明显乱时参考 ⑬ 的后处理 |
| 4 | 发版 non-fast-forward：重新 `fetch` + `merge --no-ff origin/<target>` | branch_strategy「dev_festival 热分支 push 被挤 → `git rebase origin/dev_festival`」 | 从官方 + §⑮：禁 rebase（tsv 过 driver 会吃行，且绕过合并审计） |
| 5 | 仓库装 driver：`setup.bat` / `python scripts/install_hooks.py` | CLAUDE.md：空就跑 `python scripts\install_hooks.py` | 脚本本身已分两种布局；但**本机 `C:\x3-project\gdconfig\.git` 仍存在**（旧 submodule 残留），脚本会判成独立仓、把 driver 写进老仓 config，主仓仍为空。本 skill 门①：先查 `.git` 是否存在，存在就用脚本 monorepo 分支的三条 `git -C C:\x3-project config` 等价写入并复验 |
| 6 | 五.3 损坏文件修复：`git checkout <正确 parent> -- <文件>` 再把另一方改动重新合入 | CLAUDE.md 铁律②：禁批量选边 | 不冲突：官方这步是「取底 + 重新合入另一方」，限 `tsv_structure_damage/encoding_damage`；本 skill 门② 把它列为唯一例外 |
| 7 | 五.1 `python scripts/pre_push_check.py --dry-run`（相对 gdconfig 根） | — | x3-project 里写作 `python gdconfig/scripts/pre_push_check.py --dry-run <local> <remote>`，cwd 必须是主仓根或 worktree 根（它的 git 调用不带 cwd，在 gdconfig/ 下会读到老仓） |
| 8 | 流程里只要求 `pre_push_check` + `ExportTable.py` | CLAUDE.md 铁律③ + memory：还要双向丢行审计、值级、串列、撞号 | 叠加：官方两项是底线，memory 四层是附加（官方也承认 driver 产物「是起点不是终点」） |
| 9 | conflict 零节 / 五.3 等：xlsx 过渡期处理 | conflict_audit ⑧⑨：Excel COM CalculateFull 重算公式缓存 | 从官方：xlsx 已退出 git，⑧⑨ 的 xlsx 部分作废；ExportTable 必跑那条仍有效 |
| 10 | — | branch_strategy「festival 分支不走 MR 直推」（06-30） vs 同文件后段「配置仓 dev_festival 实际走 MR」（09-10） | 从后者 + 官方迁移提示：配置仓一律 MR |
| 11 | — | 工具目录 `x3_merge_lossaudit/valueaudit/id_collide/i18n_key_diff` 曾按老仓 `tsv/` 布局写 | **2026-09-23 已修**：原件默认 `C:\x3-project` + `gdconfig/tsv/`（共用 `x3_repo_root.py`），lossaudit 找不到配置改动改为非零退出不再假绿；`mono_copies.py` 已删，直接用原工具 |

git-smart-merge（x3-project 仓内 skill）的场景 B 也有「stash pop 恢复工作区」一步（Step 5），同第 1 条处理。
