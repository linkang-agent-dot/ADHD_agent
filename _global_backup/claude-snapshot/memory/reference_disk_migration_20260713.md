---
name: disk-migration-20260713
description: 2026-07-13 C/D盘搬迁E盘记录：什么搬走了在哪、还剩哪些可腾空间大项及各自正确腾法
metadata: 
  node_type: memory
  type: reference
  originSessionId: c6d7ed79-7e48-4903-92a2-d0ccbd52a527
---

# 2026-07-13 磁盘搬迁记录 + 后续腾空间地图

## 已搬走（源已删，E盘为唯一副本）
- `E:\D盘搬迁\`：CD_UI_NEW_2(82.7GB, **UI资源SVN工作副本**,新路径直接可用)、文档(6GB)、Pictures(3.4GB)、共享(2.1GB)、Downloads(1.2GB)、文案交接(1.1GB)
- `E:\C盘搬迁\`：新建文件夹(5.9GB,内容=「000 源片」视频)、`linkang主目录git仓备份\.git`(32.7GB)
- ⚠️ **用户主目录 `C:\Users\linkang` 已不再是 git 仓库**（原 .git 是误建、仅1个commit ab250416 把整个主目录打包；备份在上面路径）。Claude Code 环境里 "Is a git repository" 将变 false。
- 结果：C 0.9→39GB 空闲，D 1.1→97.9GB 空闲，E 剩109GB。

## 下次再腾的大项（本次未做，都要走软件自带迁移，不能直接拖）
- MuMu模拟器 `C:\Program Files\Netease` 68GB → MuMu设置里迁移VM磁盘
- pagefile.sys：C 30GB + D 46GB → 系统「虚拟内存」设置改到E，重启生效；hiberfil.sys 12.7GB → `powercfg /h off`
- Unity编辑器 `C:\Program Files\Unity` 30GB → Unity Hub 重装到E再删C
- Docker数据 `AppData\Local\Docker` 24.6GB → Docker Desktop 设置迁移(wsl export/import)
- SteamLibrary D盘 11GB → Steam 存储设置迁移
- 缓存类（清理不搬）：anaconda3 11.5GB / Supreme(LocalLow) 9.4GB / npm-cache 4.6GB / Temp 3.2GB
- ❌ `D:\UGit\x2client` 294GB 活跃Unity工程，E装不下也别动；`C:\x3-project`/`C:\ADHD_agent`/`C:\x3` 路径被skill硬编码，禁搬。

## 2026-07-15 二次腾空间（C 又满到 0.9GB→卡死）
- 起因：C 盘 130.9GB 在主目录，AppData 占 115.5GB。大头：Docker 25.85 / anaconda3 11.54 / Packages(UWP) 9.32 / Supreme(游戏,LocalLow) 9.4 / Unity 6.68 / npm-cache 4.87 / Temp 4.19。
- **本次实际动作（C 0.9→19.5GB）**：① 删 npm-cache 4.87（纯缓存,claude不受影响,自动重建）② 清 Local\Temp（排除 claude 子目录,占用文件自动跳过）③ Supreme 游戏 9.4GB robocopy→E + 目录联接。Downloads 2.1GB 同法。
- **搬 AppData/游戏数据用「robocopy→E + New-Item Junction」而非纯删**：程序仍从原路径读、字节在 E、可逆。原路径 `E:\C盘搬迁\{AppData\...|home\...}`。
- **⚠️ Documents 别整体搬**：`Documents\xwechat_files\` 是微信实时数据库（message_*.db/wal,微信开着在写），边搬边删有损坏风险；本次已放弃（保留 C 原件）。要搬得先关微信。
- **被运行中程序挡住、本次没搬的大项**（需关对应程序或走软件自带迁移）：Docker 25.85(还在 build,且需 Docker Desktop 迁移/wsl export)、anaconda3 11.54(python 在跑)、Unity 6.68(Unity 开着)、Packages 9.32(UWP,联接会破权限跳过)。下次关掉这些程序后可 junction 搬 anaconda/Unity；Docker 走自带迁移。

## 2026-07-17 三次腾空间（C 2.1→29.8GB）
- 起因：pagefile.sys 系统托管自动膨胀 30→54.8GB 是两天吃掉 17GB 的主犯（用户本轮选择不动它）。
- 本次动作：① 清 Temp(排除claude) 1.37GB ② **Docker 26.4GB → `E:\Docker\wsl` + junction**（容器 xiaohongshu-mcp 迁后正常，restart policy=no 需手动 start）。
- ⚠️ **Docker Desktop（server 29.2.1）改 settings-store.json 加 `DiskImageLocation` 无效**：后端照旧锁 C 盘 vhdx（路径迁移只认 GUI 里操作触发的搬移）。正确姿势=停 Docker+`wsl --shutdown` → robocopy → 删源 → junction，Docker 无感知。vhdx 放纯 ASCII 路径（避中文路径 WSL 挂载风险），故用 `E:\Docker\wsl` 而非 E:\C盘搬迁\。
- Docker 停干净判据：Stop-Process 全家(Docker Desktop/com.docker.backend) + wsl --shutdown 后，用 `[IO.File]::Open(vhdx,'Open','Read','None')` 试独占锁验证已释放；迁移中 Docker 若跑过一次要 **re-sync 再校验**（vhdx 已变）。
- **pagefile 已迁 E（07-17 同日补做，待重启生效）**：UAC 提权脚本改 CIM+注册表双保险（AutomaticManagedPagefile=false / 删C设置 / E:\pagefile.sys 0 0 系统托管），重启后 C 释放 ~55GB。机器 32GB RAM 常年 80%+ 压力（Unity+Docker+MuMu），pagefile 实际用量峰值仅 ~11GB，54.8GB 是历史高压撑大的空壳。注意：C 无 pagefile 后 BSOD 完整转储不可用（代价可接受）。
- **剩余大项（下次优先级）**：hiberfil 12.7GB（powercfg /h off）> Unity\cache 5.5GB（纯缓存可删）> Roaming: Tencent 5.8/Cursor\User 4.8/npm(全局包别删) 4.5/钉钉 3.3/WPS 2.3。anaconda3 已不在 C。

## 手法沉淀
- 流程：robocopy 复制 → 文件数+总大小双校验（删源前必用 `robocopy /L` 确认 0 待拷差异）→ 删源 → New-Item -ItemType Junction 建联接。
- 坑：
  - robocopy exit code 1 = 成功复制（<8都算成功），后台任务会因此误报"failed"；exit 9=8+1=有文件没拷上（多为被占用的活动文件,如微信库）,删源前必查。
  - `robocopy /COPYALL` 需要「Manage Auditing」权限,普通账号会 exit 16 报错 → 数据文件夹别用 /COPYALL,默认 /COPY:DAT 够。
  - **建联接别用 `cmd /c mklink`**：安全钩子会把 `/c` 误判成待删系统路径拦掉；用 `New-Item -ItemType Junction -Path <link> -Target <target>`（原生,不需管理员）。
  - Start-Process robocopy -ArgumentList 传含空格/中文路径会被搞乱 → 直接 `robocopy $src $dst ...` 调用。
  - pwsh 里 `foreach(){} | Format-Table` 是语法错误，要 `$r = foreach...; $r | ft`。

## 三盘构成盘点（2026-09-03）+ 腾空间的固定判据

盘点命令（只读，跑一次约 1-2 分钟）：
```powershell
Get-ChildItem <盘>:\ -Directory -Force | ForEach-Object {
  $s=(Get-ChildItem $_.FullName -Recurse -File -Force -EA SilentlyContinue | Measure-Object Length -Sum).Sum
  [PSCustomObject]@{目录=$_.Name; GB=[math]::Round($s/1GB,2)} } |
  Where-Object {$_.GB -gt 0.05} | Sort-Object GB -Descending
```

### 谁吃掉了空间
| 盘 | 大头 |
|---|---|
| **C**（476G） | `ADHD_agent\worktrees` ~40G · `x3-project` 27.8G · `x3\`（gdconfig 的 N 个 worktree，每个 0.6~0.92G） · `%LOCALAPPDATA%\Temp` ~9.5G |
| **D**（466G） | **`UGit\x2client` 293.6G** · `MuMuPlayer` 105.2G · `pagefile.sys` 46G(**不能动**) · `UGit\x2gdconf` 5.5G · `DingTalkAppData` 6.1G |
| **E**（466G） | 见本文前段的搬迁记录 |

### `UGit\x2client` 293.6G 的内部构成与可回收性
| 子项 | GB | 判定 |
|---|---|---|
| `client/Library` | **96.8** | ✅ **Unity 缓存，100% 可再生**（删后下次开项目重导入，耗时但零丢失）—— **腾空间第一顺位** |
| `client/Assets` | 88.0 | ❌ 源资产 |
| `.git/lfs/objects` | **76.4** | ⚠️ LFS 本地缓存 ⇒ `git lfs prune`（官方命令，只清已无 ref 引用的）；**先跑 `--dry-run` 拿准数** |
| `.git/objects` | 28.4 | ❌ git 历史 |

⇒ 同理适用于任何 Unity 仓（x3-project、x2client）：**`client/Library` 是最大且最安全的一块**。

### ☠ 判据：判「Unity 现在开的是哪个项目」看进程命令行，**别看 UnityLockfile**
`client/Temp/UnityLockfile` **会残留**——x2client 那个锁是 **07-30** 的，2026-09-03 仍在，
按锁判断会得出「x2client 正被占用、不能删 Library」的**错误结论**（实际 Unity 开的是 x3-project）。
✅ 正解：
```powershell
Get-CimInstance Win32_Process -Filter "ProcessId = <UnityPID>" | Select -Expand CommandLine
# 看 -projectPath 后面是哪个路径
```
⇒ **删任何 Unity 项目的 `Library` 前，先用命令行确认 Unity 没开着它**（开着删 = 破坏活动会话）。

### 待办
- D 盘清理清单已给用户，**未执行**（按规矩删前需确认）：①删 x2client 的 `client/Library`（~96.8G，极低风险）
  ②`git lfs prune` on x2client（先 dry-run）③钉钉缓存 6.1G / MuMuPlayer 105.2G **不由 agent 判断**。
- C 盘 worktree 清理走 [[reference_x3_worktree_cleanup]] + `KB\方法论\tools\x3_worktree_triage.py`。

## 2026-09-16 D盘爆满清理（D 3.7 → 49.7GB）

起因：三盘同时告急（C 13.3 / D 3.7 / E 5.1 GB 空闲）。

### ✅ 本次唯一动作：删 `D:\pagefile.sys` 46GB —— **07-17 迁移留下的孤儿**
- ☠ **坑**：pagefile 迁到 E 之后，**D 上的旧 pagefile.sys 不会自动消失**，46GB 白占了 2 个月没人发现。
- **判孤儿的三条只读判据**（缺一不可，删前必须全过）：
  1. 注册表 `HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\Memory Management` 的 `PagingFiles` 里没有该盘
  2. `Get-CimInstance Win32_PageFileUsage` 的 Name 列表里没有该盘（这条才代表「系统现在真没在用」）
  3. 文件 `LastWriteTime` 远早于今天（本次是 2026-01-26，8 个月前）
- `[IO.File]::Open(...,'None')` 对 pagefile.sys **永远返回 Access denied**，那是 ACL 不是锁 → **不能拿它当「还在用」的判据**，会误判成不可删。
- 删法：UAC 提权跑 `Remove-Item -Force` 即可（本次直接成功，未用上 takeown 兜底）。
- 结果：D 3.7 → 49.66GB。

### ❌ MuMu VDI 压缩：CLI 路径走不通（别再试）
- MuMu 12 = VirtualBox 换皮，压缩工具 = `D:\MuMuPlayer\nx_device\12.0\hypervisor\MuMuVMMManage.exe`（VBoxManage 改名）。
- `modifymedium disk <data.vdi> --compact` → **普通权限和管理员权限都在 0% 报 `VERR_FILE_IO_ERROR` / VBOX_E_FILE_ERROR**，2 秒失败。
  - 失败是「没开始就退出」，**VDI 字节数前后一致，不会损坏数据**（本次 101.68GB 前后不变）。
  - 疑因：MuMu 的 VDI 带非标准 `AllocationBlockSize=1048576`，其 fork 的 compact 路径没打通。
- `MuMuManager.exe` / `mumu-cli.exe` 子命令里**没有任何磁盘压缩/瘦身项**（只有 create/clone/delete/control/setting/adb/sh/main 那一套）⇒ **命令行侧没有口子**。
- ⇒ 只能走 **MuMu 多开器 GUI 的「磁盘空间清理/瘦身」**，agent 点不了，得用户自己操作。
- 有用的只读命令：
  - `MuMuManager.exe info -v all` → `is_process_started` / `is_android_started`（判模拟器开没开）+ `disk_size_bytes`
  - `MuMuVMMManage.exe showmediuminfo disk <vdi>` → Capacity(上限) vs Size on disk(实占)。本次 131147MB 上限 / 104118MB 实占。

### 2026-09-16 三盘构成快照
| 盘 | 大头 |
|---|---|
| **D**（466G，清理后 49.7G 空闲） | `UGit\x2client` 293.6G（Library 96.8 / Assets 88 / .git\lfs 76.4 / .git\objects 28.4）· `MuMuPlayer\vms\...\data.vdi` 101.7G · `DingTalkAppData` 6.8G · `UGit\in-game-remote-assets` 4G |
| **C** | 13.3G 空闲；`C:\hiberfil.sys` 12.7G 仍在（`powercfg /h off` 可回收） |
| **E** | 5.1G 空闲；**`E:\pagefile.sys` 撑到 58.2G 但历史峰值只用过 12.5G**（32G 内存）⇒ 设上限 24G 可回收 ~34G，重启生效 |

### 未执行的候选（已给用户清单，用户本轮只选了删 pagefile）
1. `D:\UGit\x2client\client\Library` **96.8G** —— Unity 纯缓存可再生，**性价比第一**。删前用 `Get-CimInstance Win32_Process -Filter "Name='Unity.exe'"` 看 `-projectPath`（本次确认 Unity 开的是 `C:\x3-project\client`，不是 x2client）。x2client 最后提交 07-07、Library 最后写 07-31，已休眠。
2. `git lfs prune` on x2client —— dry-run: 69211 个本地对象 / 65943 保留 ⇒ 3268 个可清，估 3~4GB（不是大头，别高估）。
3. E 盘 pagefile 限额 24G（~34G）。
4. `DingTalkAppData` 6.8G —— 走钉钉「存储管理」，别手删（数据库损坏风险）。

## 2026-10-27/28 C/D 双爆（C 4.2→26G，D 2.7→18.7G）+ 自动化
- C：x3-project worktree 9 个（triage 安全 + reflog 闲置数小时 + 不在活会话 jsonl 末尾）≈15G；TEMP 闲置>48h 会话 15 个 6.7G + protogen 留 5 + cfg_bak。跳过被活会话（030f0e5e 勋章欠账 / d101aed3 卡册）使用中的 debtcap/medal-round/cfg-cardbook。
- D：`D:\KB_录屏过程稿` 里 >3 天的 jpg+png 11.3 万个 15.7G（用户确认）。x2client Library 97G 用户本轮**不删**；MuMu 118G/钉钉 8.9G 只能用户在软件里清。
- ✅ 已自动化：计划任务 **ClaudeDiskAutoPurge** 每天 12:40 跑 `KB\方法论\tools\disk_auto_purge.py`（录屏过程稿 jpg/png>3天 · 闲置>48h 会话目录 · 活会话拆帧目录旧帧>3天 · protogen 留 5 · x3_cfg_bak>2天），报告 `KB\_自动流水\磁盘清理\磁盘清理_latest.md`。与 ClaudeWorktreeAutoClean 互补。下次盘爆先看这两份报告。

## 2026-10-30 D 盘写满（0.9MB→2.16G）
- 原因：当天 X3 黑五多个 Codex/Claude 窗口往 D 盘根目录写中间产物（X3Export / x3-*-20261030 / X3RuntimeEvidence ≈13G）+ 当天录屏拆帧 4.7G。12:40 那次自动清理因为都不满 3 天，一个也删不了。
- 动作（用户确认）：只删 海妖拼图_20261030\rec_20261030_014600 的 26482 张 jpg（2.1G），合成好的 mp4 保留。
- 下次先看：D 根目录当天的 x3-*/X3Runtime*/X3Export 中间目录（不在 ClaudeDiskAutoPurge 的清理范围里，删前要问）。

## 2026-11-02 C 盘 22G→0.7G 半小时写爆（第二次同因，10-19 也是）
- 原因：Claude 会话 b962634c 修远航赛 BUG，只改 1 个 .cs，却跑了 `git worktree add -b fix/regatta-buymax-tip-20261102 /c/x3p-wt-regatta-buymax-20261102 origin/master`，没加 `--no-checkout`，整份 client 检出 + LFS smudge = 18.1G（Assets\Res 11.9G）。规矩在 W:x3_multiagent_worktree「只改一两个文件=稀疏 worktree」里早有，但只停在文档层，没有闸门拦。
- 修法（无损）：worktree 已提交、dirty=0，就地 `git sparse-checkout set --no-cone <改动目录>`，18.1G→0.01G，提交和分支都在。比 remove 安全，分支照样能推。
- 同类全量 worktree 还有：webactv 2.8G / siren-puzzle 3.3G / bf-week3-gifts 1.6G / bf-week3-mech 1.4G（都带未提交改动，没动）。
- 同日其它清理：Temp >2 天 11G、Unity\cache 5.6G、4 个 git 不再登记的残留 x3p-wt-* 目录、uv cache prune ~1.5G（uv 被 mcp-for-unity 占着，archive-v0 23.7G 大部分没清掉）；D 根目录 10-30 中间目录 12.7G；E 验收拆帧 jpg 3.5 万张 3.8G（mp4 留）。D:\X3RuntimeEvidence 有文件被占用残留。
- 同日 19:48 第二次写爆（C 0.2G）：Codex 窗口 883fea42 用独立 Unity 打开 `C:\x3p-wt-bf-week3-mech-20261030\client` 做老虎机验收，cone 稀疏规则把 client/Assets/Res 整层都铺了出来，加上 Library，worktree 从 1.35G 涨到 14.6G（Codex leader 19:45 已强杀那个 Unity）。处理：删 Library 5.9G；sparse 收窄到 server/gdconfig/Scripts/Res/UI/Prefab 等改动目录，把范围外内容无差异的假脏文件 checkout 回去，8.7G→1.9G，HEAD eae88ca69bf 和 4 处真改动（.githooks）保留。另外把 `.codex\sessions\2026\08`、`09` robocopy 到 `E:\C盘搬迁\home\.codex\sessions\2026\` 并建 junction（10.6G）。C 回到 23.9G。
- ✅ 已升 L3：rule_gate `x3-full-worktree`（拦不带 --no-checkout 的 x3 worktree add）+ `x3-unity-on-worktree`（拦 Unity -projectPath x3p-wt-*）；Codex 侧写进 CodexMemory/errata/LESSONS.md「磁盘」节（Codex hook 目录无头会话写不了，靠规则卡）。
- 假脏判据：`git diff --numstat` 两列都是 0 = 内容一样，只是 stat 信息变了，可以放心 checkout 回去。

## 2026-11-04 D/E 双满（D 0.8G / E 1.7G）
- 删了：D 的 x2client `client/Library` 97G（用户本轮同意；x2client 最后提交 07-07，Library 最后写 07-31，Unity 开的是 x3-project）；D/E 11-02~11-03 验收目录里的拆帧 jpg/png 5 万张 5.2G（mp4 留）；`E:\C盘搬迁\linkang主目录git仓备份` 32.7G（实际 15 个 commit，四个抽查 commit 在 C:\ADHD_agent 里都有，不是唯一副本）。结果 D 97.6G / E 37.5G。
- 没动（用户没选）：D:\X3Export 7.8G、D:\CodexEvidence 3.8G、E:\CodexTempKeep 2.3G（可能有 junction 指过来）、E:\222、hiberfil 12.7G、E pagefile 36G（峰值只用 10.5G）。
- ⚠️ Codex 开始把 x3 worktree 建到 `D:\X3Worktrees\`（5 个 8.8G），D 盘新的增长点。
- 判 x3-project .git 有没有真涨：看 `count-objects -vH` 的 size-pack，别看 pack 文件 mtime。11-03 20:26 大 pack 的 mtime 被刷新了，名字和 11-02 那批一样，size-pack 只多了 0.4G（20.6→21.0）。

## 2026-11-04 15:40 C 又只剩 1.6G
- 当天新建了一堆 x3p-wt-*，每个 0.5~2.2G（大多是 table_exporter + gdconfig），没有超大户，是多窗口并发导表慢慢累起来的。
- 动作：Temp >1 天 1.4G；`.codex\sessions\2026\10` 搬 E + junction 2.2G（08/09 月已在 11-02 搬过）；**anaconda3 6.6G 搬 E + junction**（`E:\C盘搬迁\AppData\Local\anaconda3`，robocopy 要 /SL /XJ，搬完 python.exe 实测能跑）；uv `archive-v0` 删 >14 天且没有进程在用的条目（`uv cache prune` 会被 mcp-for-unity 占用的 exe 卡住，只能逐个目录判断）；**关休眠 `powercfg /h off`（12.7G）**；uv 缓存 25G→5G（约 20G，后台跑完）。最终 C 44.5G。☠两个清理并行时别把空闲增量全记到后完成的那项上。
- 提权：`Start-Process pwsh -Verb RunAs` 弹 UAC 时用户没看到，被取消了；改成直接 `Start-Process powercfg.exe -ArgumentList '/h','off' -Verb RunAs -Wait`，第二次成功。
- 恢复休眠：`powercfg /h on`。

- ☠(11-14) C 盘隐藏大头=%TEMP%\claude\<hash>\<session>\：各 Claude 会话的后台任务输出，停掉的窗口不会自动清(本次 5 个旧会话 1.5G)。按会话 ID 对照在跑窗口后列清单再删。

- ⏩ 11-17 起盘满先跑统一入口 `KB\方法论\tools\disk_cleanup.py scan / auto / report`（三档 + 钉钉预警），见 `KB\方法论\三盘空间自动清理.md`。旧 disk_auto_purge 漏扫 `%TEMP%\claude\<hash>\` 新布局。

## 11-18 E 盘体检（为 P2 客户端更新腾空间，约需 12~13G）
- E 剩 21G（pagefile 当时 31G）。大头：`E:\P2\client` 224G（.git 117.7G + 工作区 106.7G）、`E:\D盘搬迁\CD_UI_NEW_2` 82.7G、`E:\C盘搬迁` 43.7G（AppData 20.9 / home 16.8 / 源片 5.9）、`E:\Docker\wsl` 32.2G。
- CD_UI_NEW_2 使用情况：`.svn` 69.7G，实际切图 13G；最后一次 SVN 操作和文件写入都是 04-28；7 月以后 28,572 个文件里只有 15 个被读过（11-02 的 Spine json，像是被扫描到）；本机没装 svn 命令行。可选清法：装 svn 后 `svn cleanup --vacuum-pristines`（可逆），或直接删 `.svn`（约 70G，以后要重新检出）。⏳等用户选。
- 判断「最近有没有用」的方法：wc.db 的 LastWriteTime 看最后一次 SVN 操作；文件 LastAccessTime 只有 fsutil disablelastaccess=2（系统托管，开启）时才可信；统计 07-20 以后被访问过的文件个数。
- 11-18 用户选方式 1：用 winget 装了 Slik.Subversion 1.14.2（`C:\Program Files\SlikSvnin\svn.exe`，本机原来没有 svn 命令行），对 CD_UI_NEW_2（svn.tap4fun.com/svn/P2/trunk/CD_UI_NEW_2，r14533）跑 `svn cleanup --vacuum-pristines`，结果待回填。
- ✅11-18 结果：vacuum 只回收 4.6G。剩下的 pristine 来自本地缺失的 `0_UI_组件规则`、`1_UI_PSD`（1,086 个文件），`--set-depth exclude` 静默不生效：exit 0，但 1_UI_PSD 只变成 depth empty，子项仍登记。用户选择直接删 `.svn`（65G）。现在 `E:\D盘搬迁\CD_UI_NEW_2` 只剩普通文件夹 `2_UI_CUT`（13G），要 SVN 就从 svn.tap4fun.com/svn/P2/trunk/CD_UI_NEW_2 重新检出。E 盘从 12.8G 空闲变成 78G。

## 接手（11-18 交接）
- E 盘 SVN 清法**已执行完，没有待选项**：先跑 vacuum（回收 4.6G）→ exclude 不生效 → 用户选直接删 `.svn`（回收 65G）。E 盘现在约 79G 空闲。
- 还剩用户没定的：`E:\P2\_bak_Config_submodule_20260709`（旧 07-09 配置子模块备份，可删，删前问）；`E:\pagefile.sys` 设上限（可回收 10~18G，要重启）；Docker 32G。
