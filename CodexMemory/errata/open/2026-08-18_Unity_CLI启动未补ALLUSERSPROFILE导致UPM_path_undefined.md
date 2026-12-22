# Unity CLI启动未补ALLUSERSPROFILE导致UPM path undefined

- 日期：2026-08-18
- 现象：feature worktree首次Unity batch启动在Package Manager报The path argument must be of type string. Received undefined
- 根因：Codex托管PowerShell缺ALLUSERSPROFILE，已读unity-cli-routing明确要求仅给当前进程补C:\ProgramData但首次启动漏设
- 处理：重启Unity前仅设置当前PowerShell进程env:ALLUSERSPROFILE=C:\ProgramData，再跑同一探针
- 状态：已修正

- 再犯 2026-08-18：Unity Package Manager project:resolve-packages 返回500，path参数Received undefined，所有包未加载并引发UI/Newtonsoft/Protobuf成片编译错误

- 再犯 2026-08-18：Unity 2022.3.61f1c1 批处理打开新worktree后报 path argument must be string, received undefined，未生成meta

- 再犯 2026-08-20：unity open 报 Unable to resolve config folder: ALLUSERSPROFILE is not set

- 再犯 2026-08-25：Select-String 零匹配时 hits.Path 为 null，继续管道到 Split-Path 触发 Cannot bind argument

- 再犯 2026-11-02：此前独立WT两次启动UPM500，泛查manifest缓存与noUpm后未解决；leader补充同日集卡册已验证的子进程环境修复

- 再犯 2026-11-20：R5b移除-noUpm后UPM自身报path argument must be string received undefined，尚未进入编译。

- 再犯 2026-12-11：Unity batchmode 退出1，UPM报 The path argument must be of type string，未进入编译

- 再犯 2026-12-11：Codex 直接启动同机 61f1c1 空工程时 UPM 报 path undefined；项目及空工程都失败，曾归因为本机无头 UPM 出错。验收人在同机同版本成功。
