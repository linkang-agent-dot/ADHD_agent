# html-to-ugui verify_prefab 不支持 ui-script 参数

- 日期：2026-08-13
- 现象：给 verify_prefab.py 传 --ui-script 导致 CLI 报 unrecognized arguments
- 根因：把其他校验脚本参数套用到 prefab verifier
- 处理：按 --help 仅传 --prefab、--spec、必要时 --assets-root/--strict
- 状态：已修正
