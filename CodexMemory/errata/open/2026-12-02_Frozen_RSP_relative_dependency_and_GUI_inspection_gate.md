# Frozen RSP relative dependency and GUI inspection gate

- 日期：2026-12-02
- 现象：Bee RSP relative Asset path resolved below worktree root; GUI inspection writer flagged as GUI because command contained prefab path.
- 根因：Raw Bee RSP assumes client cwd; GUI hook shell heuristic matched write_text and prefab in the same command.
- 处理：Resolve RSP dependency flags against the actual read-only client root before freezing; write inspection JSON through a patch and run inspect before editing GUI.
- 状态：已修正

- 再犯 2026-12-09：首次用一条命令读取 GUI 源与 prefab、仅在 E 盘写 inspection JSON，仍因缺 inspection 被物理拦下

- 再犯 2026-12-16：共享 Unity 排队时直接用主仓 Bee rsp 替换 R7 文件，报旧协议缺 luckyHistory 及旧排行榜缺 RankIdsByType；写入前 GUI 钩子还要求先单独建 inspection 台账。
