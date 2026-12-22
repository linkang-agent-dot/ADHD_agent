# cone模式sparse-checkout add不接收前导斜线模式

- 日期：2026-11-13
- 现象：fishing-scene-v7补齐hook依赖时提示specify directories rather than patterns (no leading slash)
- 根因：沿用non-cone worktree的/something/参数未先核对cone模式
- 处理：先查core.sparseCheckoutCone，cone模式只传目录名；失败期间保留目录，不移除
- 状态：已修正
