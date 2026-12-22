# worktree未检出client子模块导致资源复制失败

- 日期：2026-08-12
- 任务：将马戏抽奖Prefab真实Sprite复制到英雄至尊AIDocs
- 现象：C:\x3-wt-hero-demo\client\Assets 下所有源图均不存在
- 根因：隔离worktree只含AIDocs/gdconfig/x3-docs，client子模块未检出；误把主工程路径替换成worktree路径
- 处理：固定从 C:\x3-project\client\Assets 只读复制到 worktree AIDocs，复制前先 Test-Path 源根
- 状态：已修正

- 再犯 2026-08-13：在 client/Assets 对全部 .meta 内容搜索 VideoRoot prefab GUID，24秒超时

- 再犯 2026-08-20：移动 C:\x3-wt-hero-demo 空壳时返回文件正被另一进程使用，其余五个空壳移动成功

- 再犯 2026-08-20：rg 在 gdconfig worktree 下查询 Assets 路径时报系统找不到路径

- 再犯 2026-08-27：定向rg误用client/Assets/Scripts/UI/Role路径导致文件不存在

- 再犯 2026-11-12：在新稀疏worktree读AIDocs/common-rules/localization.md报路径不存在

- 再犯 2026-11-13：按client-ui-common-rules提供的AIDocs/common-rules/popup.md路径读取失败
