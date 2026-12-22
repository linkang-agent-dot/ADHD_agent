# 稀疏 worktree 直接跑 GenCSharp 缺少 Cfg 目录

- 日期：2026-09-01
- 现象：GenCSharp.py 复制 CfgProtoTextEx.cs 时因客户端稀疏 worktree 未展开 Assets/Scripts/CSShared/Common/Cfg 而 FileNotFoundError
- 根因：只展开了功能文件目录，未在生成协议前把生成器会写入的 Cfg 目录加入 sparse-checkout
- 处理：先 git sparse-checkout add client/Assets/Scripts/CSShared/Common/Cfg，再运行 GenCSharp；生成后只保留目标协议产物
- 状态：已修正

- 再犯 2026-11-16：rg读取common及Scripts/GameCommon不存在路径，导致批量查询exit2
