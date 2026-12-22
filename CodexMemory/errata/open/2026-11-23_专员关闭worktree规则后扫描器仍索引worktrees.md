# 专员关闭worktree规则后扫描器仍索引worktrees

- 日期：2026-11-23
- 现象：巡检exit0但errors连续含worktrees/process_dirs KeyError，进程目录分类没有执行
- 根因：do_scan不论规则是否存在都调用耦合扫描器；专员有意禁worktree规则后触发
- 处理：专员同时关闭依赖worktree的广泛目录规则；分发层仅在两个kind均存在时调用，默认全量规则行为不变，dry-run验证errors空
- 状态：已修正
