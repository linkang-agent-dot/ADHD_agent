# 全 Assets 搜索 EffectDisplay 超时

- 日期：2026-08-06
- 任务：核查英雄主页视频展示生命周期
- 现象：在 `client\Assets` 全量递归搜索 `class EffectDisplay|VideoDisplayKey` 超过工具时限并被终止。
- 根因：X3 Unity 资产仓体量大，直接对全 Assets 扫全部 `.cs` 范围过宽。
- 处理：先用 `rg --files` 按文件名定位组件，再仅搜索脚本目录/命中文件；本次只读检查未造成工程改动。
- 状态：open

- 再犯（由 2026-08-10_x3_asset_rg_scope_timeout_video.md 合并，2026-08-11）

- 再犯（由 2026-08-10_x3_displaykey_broad_rg_timeout_tiamat.md 合并，2026-08-11）

- 再犯（由 2026-08-11_x3_memcard_broad_parallel_rg_timeout.md 合并，2026-08-11）

- 再犯 2026-08-17：指定 client.py --timeout 5，外层 10 秒仍未返回并被终止

- 再犯 2026-08-20：查VideoDisplayKey时一个不存在的根导致rg输出路径错误

- 再犯 2026-12-04：从 D 盘证据暂存向 C 盘 Unity Assets 原子替换时 WinError17，原文件未变。
