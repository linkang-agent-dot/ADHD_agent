# git log --follow 路径参数在当前命令中被解析为多个 pathspec

- 日期：2026-08-31
- 现象：查询 Marble 文件历史时 git log origin/dev --oneline --follow -- <path> 返回 --follow requires exactly one pathspec
- 根因：未先用普通 path log 验证参数组合，直接套用了 --follow 变体
- 处理：改用 git log <ref> -- <exact-path>；仅在确需跨重命名且参数经帮助或最小命令验证后再加 --follow
- 状态：已修正
