
- `x3_debt_recycle_batch.py`：扣道具热更表 DebtRecycle 从名单 CSV 生成新批次（VersionID 自动 max+1、ID 顺延、CSV 引号格式、只在末尾追加 LF）。2026-09-28 周年勋章追回固化。
- C 盘空间清理先读 `..\X3_C盘清理决策.md`：按当日可回收量排序，复用 `disk_auto_purge.py` 与 `x3_worktree_autoclean.py`，uv/LFS/Git 历史分级处理并记录实际空闲增量。
- `test_cleanup_reporting.py`：验证清理预览无删除/备份副作用，以及目录删除失败不误报全部成功。2026-10-30 两脚本预览改为独立报告，正式报告不被预览覆盖。
- [AgyDispatch](../../../AgyDispatch/README.md)：Gemini/agy 的 ACP 终端对话与本地派单窗口；支持多轮、resume、用户优先队列、send/list、独立 reports/watch，以及8GiB内存告警和Windows Job进程树清理。入口 `C:\ADHD_agent\AgyDispatch\agy_chat.cmd`；不修改原Codex派单体系。（2026-11-24）
- `x3_reserve_activity_type.py`：x3-docs项目3645正式活动类型占号；先读登记表和X3三条线常量，默认仅预览，`--apply`按last_commit_id守卫提交并GET回读，遇并发重算、同常量幂等。异族大富翁510首用验证，开发入口见`KB/产出-数值设计/X3_12月圣诞节/异族大富翁_开发_20261125/README.md`。（2026-11-25）
- `x3_unity_bg_launch.py`：共享 Unity 后台无焦点 + 脱离 Job Object 启动器（`status` / `launch --who <owner>` / `minimize`）；通过 WMI `Win32_Process.Create` + `ShowWindow=7`（`SW_SHOWMINNOACTIVE`）由 `WmiPrvSE.exe` 托管拉起，退出 agent 命令后持续存活，内置租约前置防抢门禁、同工程防双开复用与 21891/6401 二次探活，统一输出 `RESULT: {json}`。（2026-12-04）
- `x3_nightly_build_and_awm.py`（配套 worker 模板 `x3_nightly_awm_worker/run_x3_nightly.sh`）：X3 夜间 Jenkins `x3-apk-mono` 自动打包 → OTA 真实 APK 直链解析 → AWM 云真机装包/切环境/跳 FTE/截屏录屏 → E 盘落盘 + 本机 ffmpeg 抽帧 + 单文件 Base64 HTML 报告全流程编排器；提供 `preflight`（纯只读全项预检）与 `run`（支持 `--dry-run` 5 阶段演练、`--schedule-at`、MIUI 自动排雷、租约 `try...finally` 必还、下班并发 ≤2 / 同机失败 2 次熔断、JWT 双向脱敏门禁）。（2026-12-07）
