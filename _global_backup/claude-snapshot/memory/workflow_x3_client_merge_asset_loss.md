---
name: workflow-x3-client-merge-asset-loss
description: X3 client 代码仓合并会静默吞掉二进制资源——「零内容合并」判据 + 文本/二进制不对称机理 + 合并后的丢文件审计三步
metadata:
  type: project
---

X3 **client 代码仓**（`C:\x3-project`）的合并有两个 gdconfig 那套审计**查不到**的坑，2026-08-27 斯库拉立绘打包事故实证：

**① 零内容合并（`-s ours`）**：合并结果树 == 某个父的树 ⇒ 另一父的内容一个字节都没进来，却被记成祖先、永久污染 merge-base。该事故里 `2a9ead6ba8d` 一次吞掉 **300 个文件**，全程零冲突零提示。判据一行：
`[ "$(git rev-parse $M^{tree})" = "$(git rev-parse $M^1^{tree})" ] && echo 等价-s ours`

**② 文本/二进制不对称**：一侧删、另一侧没碰的文件 → git 自动取删除、**不报冲突**；而登记表是文本、两边都改过 → 必冲突 → 人解冲突时保住自己那侧的登记行。于是 **DK 登记回来了、png 没回来**，指向不存在的资源 → 打包报缺失。凡「索引是文本、实体是二进制」的成对结构都会这样漂移：DisplayKey↔png、Dialogue↔voice mp3、纪念卡↔`*_dynamic.mp4`。

**Why:** `x3_merge_lossaudit.py` 只审 tsv/i18n 的**文本行**，对「整个二进制文件消失」是盲区；合并冲突提示也只覆盖文本。两个盲区叠一起 = 资源丢了没人知道，直到打包炸。

**How to apply:** client 仓合并后收口三步——(1) 跑上面那条树相等判据；(2) 对两个父各跑 `git diff --name-status --diff-filter=D $M^N $M | grep -vE '\.(cs|asset|txt|md|json|proto|def)$'` 看有没有实体资源被吃；(3) 只要动过 `Display_*.asset`/`Path_*.asset`，跑 `KB\方法论\tools\x3_dk_registry_check.py` 成对复核（它本能一次抓到本次事故）。非破坏性复现冲突集用 `git merge-tree --write-tree --name-only <p1> <p2>`。

**③ force-push 会把已推成功的提交从分支上抹掉**（2026-08-27 同一天第三次内容丢失）：`git push` 打印了 `A..B` 成功，13:16 再看远端已不含它，覆盖者是同账号的另一条会话。**判「我的改动还在不在」永远拿内容跟 `origin/<branch>` 比**（`git show origin/<br>:<文件> | grep -c '<特征串>'`），别信 push 输出。发现被冲掉**别 force 抢回去**，在当前 tip 上重新落一次并在 message 写明原委。详见 [[reference_x3_repo_lfs_and_pipeline_pitfalls]] 第四个假信号。

**合远端被挡时的三类阻塞，先比 hash 再决定丢不丢**（同日实证，三处全是零损失解掉的）：①未跟踪文件挡住远端新增 ②工作区已改文件挡路 ③路径带空格——**先 `git hash-object` 跟 `git rev-parse origin/<br>:<路径>` 比**，一致就直接删/还原（merge 会原样带回，零损失）；只有真不同的才需要人拍板。本次 5 个阻塞里 4 个都是「内容其实就是远端内容」。

🔴 **遗留未闭环**：该事故只补回了 55 张斯库拉 png，另外 **84 个实体资源**（74 条海妖寻踪 7100-7211 语音 mp3 / 9 个纪念卡 85 `_dynamic.mp4` / 1 张 SirenTracking 按钮图）+ 8 个立绘管线脚本，在 origin/dev 和 origin/dev_festival **至今都还缺**。完整清单、恢复命令、逐提交实证见 `C:\ADHD_agent\KB\方法论\X3客户端仓_合并丢资源事故与审计_20260827.md`。

关联 [[workflow_x3_config_merge_truth]]（配置仓侧）· [[workflow_x3_dk_registration]] · [[reference_x3_repo_lfs_and_pipeline_pitfalls]]
