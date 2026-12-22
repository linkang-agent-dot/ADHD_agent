# html-to-ugui verify_prefab 不支持 ui-script 参数

- 日期：2026-08-13
- 现象：给 verify_prefab.py 传 --ui-script 导致 CLI 报 unrecognized arguments
- 根因：把其他校验脚本参数套用到 prefab verifier
- 处理：按 --help 仅传 --prefab、--spec、必要时 --assets-root/--strict
- 状态：已修正

- 再犯 2026-09-01：PowerShell 双引号参数内嵌 C# 双引号被拆成多个 CLI 参数，telnet_eval 报 unrecognized arguments

- 再犯 2026-11-21：静图16已上传后，全站回归runner的argparse拒绝新subset-verifier，尚未开始线上回归
