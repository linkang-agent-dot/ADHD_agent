# X3 搜索范围与 errata README 路径错误

- 日期：2026-08-07
- 任务：调查 X3 节日活动合服后被屏蔽
- 现象：组合 `rg` 把不存在的 `C:\x3\gdconfig\def` 当搜索根目录，导致命令 exit 1；随后按错误路径读取 `errata\open\README.md` 再次失败。
- 根因：执行前未先解析仓库实际目录；误把规范中的“同目录 README”理解为 `open` 子目录内，而真实文件位于 `errata\README.md`。
- 处理：先用已确认存在的路径执行定向搜索；errata 格式统一读取 `C:\ADHD_agent\CodexMemory\errata\README.md`。
- 追加现象：首次启动 explorer 时使用 `fork_turns=all` 同时指定 `agent_type=explorer`，运行时拒绝该组合。
- 追加处理：任务说明已自包含，改用 `fork_turns=none` 后再指定 explorer 类型。
- 追加现象：轮询子任务时传入 `timeout_ms=1000`，低于工具允许的 10000ms 下限，被参数校验拒绝。
- 追加处理：后续轮询使用至少 10000ms，并在等待期间继续主线程非重复工作。
- 追加现象：`ExportTable.py` 修改前基线使用 120 秒命令超时，尚未输出结论即被工具以 exit 124 终止。
- 追加处理：将 X3 全量导表视为长任务，改用更长命令超时并分段 yield；超时不判为配置失败。
- 追加现象：同步 `dev_festival` 时沿用调查阶段的 138 条旧值断言，但切到最新 `origin/dev_festival` 后实际只剩 137 条，断言失败并中止写入。
- 追加处理：分支同步必须在目标分支重新求集合，并与已落地分支做 ID 差集定位；不能把早先远端快照数量当成当前事实。确认差异业务状态后，再以该分支当前旧值集合执行。
- 追加现象：master MR 源分支 `fix/festival-merge-shield-0807` 的 Jenkins 导表 #2560 返回 FAILURE；同补丁在 master 基线本地导表及 dev/qa/dev_festival Jenkins 均通过。
- 追加处理：不把流水线 FAILURE 直接等同于配置失败；读取 consoleText 定位分支解析、代码分支或 schema-gate 等具体失败边界后再处理。
- #2560 根因结论：MR !290 已在任务启动后合入 master，GitLab 删除源分支；Jenkins 随后 `git fetch origin fix/festival-merge-shield-0807` 报 `Couldn't find remote ref`，属于已合并分支消失的竞态，不是导表内容失败。后续直接验证合入后的 master。
- 状态：open
