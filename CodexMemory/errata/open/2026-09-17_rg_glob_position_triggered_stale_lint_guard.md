# rg glob position triggered stale lint guard

- 日期：2026-09-17
- 现象：A read-only rg --files search was blocked because -g appeared after the path.
- 根因：I followed current ripgrep semantics but did not accommodate the host stale lint gate that still enforces -g before paths.
- 处理：Place -g before every path argument on this host even though ripgrep itself accepts either order.
- 状态：已修正

- 再犯 2026-09-20：PowerShell 中先写路径再写 -g 导致 rg-glob-after-path 拦截

- 再犯 2026-12-16：查圣夜截击录制交接时，命令包含路径之后的 -g，被 LINT-GATE:rg-glob-after-path 拦截。
