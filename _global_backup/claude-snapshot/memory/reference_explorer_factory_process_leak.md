---
name: reference_explorer_factory_process_leak
description: 本机出现几十个 explorer.exe，其实是各窗口用 explorer/start/os.startfile 打开文件后残留的 /factory COM 进程（每个约 140MB，累计几 GB），判别方法和处理办法
metadata:
  node_type: memory
  type: reference
  originSessionId: 3824077e-4f45-4e79-8f52-a8717ea111cb
  modified: 2026-12-01T07:08:07.674Z
---

**现象（2026-12-01 实测）**：用户只开了 1 个资源管理器窗口，进程列表里却有 25 个 explorer.exe，私有内存合计 4.2 GB。
- 真正的 shell 只有 1 个：命令行是 `C:\windows\Explorer.EXE`，父进程是登录进程，约 900 MB。
- 其余 24 个的父进程都是 svchost，命令行是 `explorer.exe /factory,{75dff2b7-6936-4c06-a8bb-676a7b00b24b} -Embedding`（也有 `{682159d9-c321-47ca-b3f1-30e36b2ec8b9}`）。它们没有窗口，每个 120~190 MB，从 11-16 起陆续出现、一直不退出。

**来源**：各 Claude/Codex 窗口为了给用户看 HTML 或文件夹，调用了 `explorer <路径>`、`start`、`Invoke-Item` 或 Python 的 `os.startfile`，系统通过 COM 拉起单独的 explorer 宿主进程；窗口关掉后，这个进程常驻不退。

**判别**：`Get-CimInstance Win32_Process -Filter "Name='explorer.exe'"`，看 CommandLine 里有没有 `/factory` 加 `-Embedding`。有就是残留，没有就是主 shell。

**处理**：
- 结束带 `/factory` 的那些进程即可，主 shell（不带参数的 Explorer.EXE）不动。结束进程前先征得用户同意。
- 预防：打开 HTML 给用户看时，直接调用浏览器 exe（chrome/msedge）加文件路径，不要经过 explorer、start、os.startfile。

关联：本机内存长期吃紧时的其他大户见 [[disk_cleanup_unified]]。另外 Windows Terminal 长开会让回滚缓冲膨胀到 7 GB 以上，Unity 共享实例要每天找空档重启一次。
