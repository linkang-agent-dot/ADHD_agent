---
name: unity-editor-stuck-diagnosis
description: Unity Editor 一直读条/卡死的诊断链路（进程CPU增量+日志三件套定位卡点，不用瞎等）
metadata: 
  node_type: memory
  type: reference
  originSessionId: 3b1aba42-1219-4e1a-9d3d-9e5abdfa0ef0
  modified: 2026-08-18T09:46:04.273Z
---

# Unity Editor「一直读条」诊断链路（2026-07-07 X3 客户端实战沉淀）

## 🔴 情形 A：不是卡死，是**大批量 reimport**——定位「谁动了盘」三步法（2026-07-29 实战）
症状＝Editor.log **秒级持续在写** `Start importing Assets/... -> (artifact id ...) in 0.xx seconds`，一跑一个多小时。这不是卡死，是真在干活，**别强杀**（中断会让 Library 半残，下次重来更久）。查元凶：
1. **看在导什么**：`Get-Content Editor.log -Tail 25` → 本次是 `Assets/Res/Audio/Voice/*.mp3`，每个 0.2~0.8s × 数千个＝小时级。
2. **看资源何时落盘**（关键一步，直接指认时间点）：
   ```powershell
   Get-ChildItem <资源目录> -Recurse -Filter *.mp3 |
     Group-Object { $_.LastWriteTime.ToString("MM-dd HH:00") } | Sort-Object Name -Descending
   ```
   出现「今天某小时突然 N 百个文件」＝那个时间窗有人动了盘。
3. **用 reflog 对时间**：`git reflog --date=format:"%m-%d %H:%M"` → 本次命中 `reset: moving to origin/dev_festival`，`git diff <旧> <新> --stat` 显示 **4385 files / 286225 insertions** ＝ 全量 reimport 的真凶。
- 🪤**判反了的两个坑**（本次都踩过，别重蹈）：①**看到 `M xxx.mp3.meta` 别当成原因**——`.meta` 被改是 Unity import 的**产物**不是起因；②**先查 `.gitattributes` 再赖 LFS**——本次 mp3 **不是** LFS 跟踪（只有 `*.bytes` 是），所以 `git lfs pull` 根本碰不到它，怀疑方向一开始就错了。**mtime 变但 `git status` 不报内容改 ＝ 文件被同内容重写**（reset/checkout 的典型副作用），Unity 只认 mtime 就会重导。
- ✅**预防**：Unity 项目里**别对整仓 `git reset --hard origin/<br>`** 去拿几个产物文件——它重写数千文件 mtime＝必然触发小时级 reimport。只要某几个文件就用 **`git checkout <ref> -- <精确路径>`**（本次取 ProtoGen 两个 .bytes 即此法，只重导几个 TextAsset，秒级）。

### 情形 A 的第二种元凶：资产管线数据库被重建（2026-08-18 实证，git 无辜）
mass reimport 不一定是 git 动了盘——先查 **`Library\ArtifactDB` / `SourceAssetDB` / `Artifacts` 目录的 CreationTime**：三者创建时间=今天、而 Library 其余文件是老日期 ⇒ 资产库被删/损坏重建，Unity 对全项目做**首次导入级全量 reimport**（本次 36k+ 资产、约 2h）。此时 reflog 查出来的 checkout/rebase 若只动几百个文件，解释不了几万条 import，别冤枉 git。判进度=`Select-String Editor.log -Pattern "^Start importing" | Measure` 对比 `find Assets -name "*.meta" | wc -l` 总量；近段速率看尾部 200 条 `in X seconds` 平均。同样**别强杀**，中断后下次从头再来。

## ⚠ 情形 D：「看着卡」但其实是 **收尾慢 + 日志洪泛拖慢**（2026-09-22 X3 客户端实测）

症状：标题 `Completing Domain (busy for 02:02)...`，界面发顿，游戏 Fps 只有 11.5，
MCP `editor/state` 报 `ready_for_tools:false / blocking_reasons:["stale_status"]`。

**先分清它和情形 C（真死锁）——两条判据正好相反**：

| 判据 | 情形 C 死锁 | 情形 D 本例 |
|---|---|---|
| 20 秒 CPU 增量 | ≈ 0（0.03s） | **4.2 s（≤21%）** |
| `Editor.log` 20 秒增量 | 0（长时间零写入） | **88 KB** |
| 结局 | 不会自愈，只能强杀 | **自己走到就绪态** |

⇒ **`Completing Domain` 正常也会走两分钟**（X3 程序集多）。
只要 **CPU 增量>0 且日志在涨，就别杀**，等标题变成 `<工程名> - <场景> - ... <DX11>` 即就绪。

☠ **`ready_for_tools:false` + `stale_status` 不能当「Unity 挂了」的判据**：
编辑器一发顿心跳就滞后（本例 age 达 21.8s），这是**常态**。
判死活一律看【窗口标题 + CPU 增量 + 日志增量】三样，别只看 MCP 的 ready 标志。

**发顿的真因 = TGS SDK 全天候刷日志，且每条 `Debug.Log` 都抓完整调用栈**：
- `Editor.log` 已 **47 MB**，还在以 **~4.4 KB/s** 涨
- 最后 3000 行里：**21% 是调用栈行**（`StackTraceUtility:ExtractStackTrace` / `UnityEngine.DebugLogHandler`）、
  **7% 是 TGS 心跳**（`WsChatManager OnReceiveStanza` 聊天 WebSocket ping / `MailImpl Get` / `Mail Polling` /
  `TgsWebSocketCore isOnline` / `Update game time`，每 3~6 秒一轮）
- 贵的不是写文件，是**抓栈**；再叠 Console 窗口持续累积条目

**缓解（不用重启）**：
1. 清 Console（`read_console` 的 `action:"clear"`，或窗口 Clear）
2. Console 窗口右上菜单 → `Stack Trace Logging` → **`Log` 设成 `None`**（只降 Log 级，Error/Exception 保留）
   —— 这一项直接抹掉那 21% 的开销
3. 日志涨到几十 MB 后可直接删 `%LOCALAPPDATA%\Unity\Editor\Editor.log`（Unity 会新建）

📌 顺带：本例还能解释前面截图里游戏 **Fps 11.5** —— 不是机器差，是抓栈拖的。

## 🔴 情形 C：卡在「Reloading Domain」——域卸载死锁（2026-09-21 实证）

症状＝窗口标题 `Reloading Domain (busy for 08:03)...` **计时器一直在走**，界面点不动。

**「计时在走」不代表有进展**。四条判据凑齐就是死锁、不会自愈：

| 判据 | 死锁时的值 |
|---|---|
| 主线程 CPU 增量 | **≈ 0**（20 秒内 0.03s）→ 没在算，在等 |
| `Editor.log` | **长时间零写入**（本次 6 分钟） |
| MCP bridge 端口 | 消失（域重载期间下线，属正常，但可当"还没重载完"的旁证） |
| 日志尾部 | 停在某个 **SDK 后台线程的调用栈** |

**元凶怎么认**：看 log 尾部那截线程栈 + 附近的 `ThreadAbortException`。
本次是 `TGS.TGSOperationQueue.Start()` —— 域重载要先 Abort 所有托管线程，
**TGS SDK 那个后台队列线程不响应 Abort**，Unity 就无限等它。同一条报错当天更早的日志里也出现过，
属工程既有问题，与当次代码改动无关（判据：当次改动若只是 prefab rect / 普通字段，没有静态构造与线程，就不可能卡域卸载）。

- 2026-10-19 第二次复现：Play 中改了一个 .cs（预购 UI 摆位），停 Play 触发重编 → `Reloading Domain` 卡 2:47、CPU 0.03s/20s、日志 0 增长、尾部仍是 `TGSOperationQueue.Start` ThreadAbortException。⇒ **只要在 Play/登录过 TGS 后重编脚本就可能触发**；给用户预览代码改动前先提醒「卡住就是这个，需强杀重开」。 本次按六步强杀重开，从启动到 `client - GameBoot ... <DX11>` 约 3 分 10 秒（Package Manager → Open Project → Compiling ×2 → Completing Domain → Compiling shader → 就绪），0 个 error CS；Library 未触发大规模重导。

**处置**：只能 `Stop-Process -Id <主编辑器PID> -Force`。强杀前先确认产物都已落盘
（prefab 走 `SaveAsPrefabAsset`、`.cs` 直接写盘、导表 bytes 已拷入 client）——满足就只是 Library 部分重导，不丢数据。
⚠️ 与情形 A 区分：A 是**日志在秒级刷 `Start importing`**（真在干活，别杀）；C 是**日志完全不动**（在等，杀）。

**强杀重开六步**（2026-09-21 走通，全程约 2 分钟）：
1. **先记启动命令再杀**：`(Get-CimInstance Win32_Process -Filter "ProcessId=<PID>").CommandLine`
   —— 本机是 `Unity.exe -projectPath C:\x3-project\client`（Hub 装的 2022.3.61f1c1）。杀完就查不到了。
2. `Stop-Process -Id <主编辑器PID> -Force`
3. 清残留：`UnityShaderCompiler` / `UnityPackageManager` 全部 Stop-Process（**别碰 Unity Hub 和 Unity.Licensing.Client**）
4. ☠ **删 `<工程>/Temp/UnityLockfile`** —— 强杀不会自己清，留着会挡重开
5. `Start-Process <ExePath> -ArgumentList "-projectPath","<工程>"`
6. 轮询窗口标题等就绪：`Compiling Scripts → Completing Domain → Open Project → Hold on → <工程名> - <场景> - ... <DX11>`
   ⚠️ 判就绪别只排除 `Compiling|Reloading`，**`Completing Domain` / `Hold on` 也要算没好**（第一次就这么误判过）。

**重开后必须复核产物还在**：prefab 用 bridge 读回关键节点的 size/pos，代码看 `read_console` 是否 0 error。
本次四项（LevelFlow 位移、BtnGoGet 尺寸位置、PanelInner 纯色、RailTrack 宽度+图标已删）全部无损 ——
因为改动都是**落盘写文件**（`SaveAsPrefabAsset` / 直接写 .cs / 拷 bytes），不依赖编辑器内存态。

## 🪤 附带：`git merge-base --is-ancestor` 判「提交丢没丢」会**假阳性**
reset 后拿 `--is-ancestor <commit> origin/<br>` 判断，返回 false **不等于工作丢了**——若那些改动是被 **cherry-pick / 别人重新提交**进远端的，**commit hash 变了但内容在**。**必须验内容**：`git show origin/<br>:<文件> | grep <关键符号>`、`git cat-file -e origin/<br>:<新增文件>`、`git diff origin/<br> <commit> -- <文件>`（空输出＝内容一致）。本次三笔"丢失"提交经此法验证内容全在。

不猜、不瞎等，四步定位卡在哪：

1. **认清进程**：`Get-CimInstance Win32_Process -Filter "Name='Unity.exe'"` 看 CommandLine——带 `-name AssetImportWorkerN` 的是后台导入 worker（正常），真正的编辑器只有带 `-projectpath` 的那个。别被"好几个 Unity 进程"吓到。
2. **测活性**：对可疑 PID 取两次 `CPU` 差值（隔 8 秒）。单核满转(增量≈间隔的80%+)=在算东西或死循环；0 增量=挂起等待。忙碌弹窗标题 `Hold on (busy for mm:ss)` 计时器在走只说明 UI 活着，不代表有进展。
3. **看日志三件套**（都在 `<项目>\Logs\` + `%LOCALAPPDATA%\Unity\Editor\Editor.log`）：按 LastWriteTime 排序找最近在写的；`shadercompiler-*.log` 末尾 `Cmd: shutdown` = shader 编译已正常收工；**Editor.log 长时间（>10min）零写入 + 主线程满转 = 卡死在无日志的循环里**，基本不会自己好。
4. **识别退出流程**：Editor.log 出现 `SaveDefaultWindowPreferences` / `Killing ADB server` / `Input System Shutdown` / `Licensing channel disconnected` = 编辑器在执行退出。卡在这之后 = 卡在 quit 收尾；此时强杀风险较小（布局已保存、ADB 已关），最坏 Library 部分重导。

5b. **Editor.log 的 error CS 可能是上一轮编译的旧错误残留**：文件已修但 Unity 没获焦点没 Refresh 就不会重编，log 尾仍是旧错。判法=先核盘上文件是否已修（grep 报错行现值），已修→让用户切回 Unity 窗口重编（必要时 Ctrl+R），别照旧日志重复改代码（2026-07-17 扭蛋机实证）。
5. **「卡编译」可能根本不是卡**：主线程 CPU 0 增量 + Editor.log 见 `All compiler errors have to be fixed before you can enter playmode!`/`ShowCompileErrorNotification` = 编译错误挡 Play 非卡死——`Select-String Editor.log -Pattern "error CS"` 直接拿错误清单（2026-07-17 集结基金幽灵列实证）。

6. **「卡进度条 75%」可能是游戏内 loading 非编译**：Editor.log 秒级持续在写且内容是 TGS SDK 心跳/`Connect gateway` = 已进 Play，卡的是登录连服。反复 `Connect gateway <ip> <port>` 重连循环 = 网关不通。判共享服务挂 vs 本机网络/Clash：**同一台目标机多端口对比测**（如 151 的 Mongo:27017 通而 etcd:2379 不通 = 那边服务挂，非本机问题；ping 通 TCP 不通不足以定性）。etcd 挂 → 本地服 `InitDiscoveryAsync` gRPC DeadlineExceeded 起不来 → 找管共享基建的同事，本机无解（2026-07-18 实证：共享 Gate 172.20.90.171:10011 + etcd 172.20.90.151:2379 同时宕）。

**坑**：X3 环境有 `UnityAutoQuitter` 伴生进程，会向编辑器发退出指令——用户没点关闭但编辑器进了退出流程时，先怀疑它。

关联：[[reference_x3_unity_mcp]]

## 🔴 情形 C：**0 CPU + 日志静默 + 桥端口消失 = domain reload 死锁**（2026-08-04 我亲手撞出来的）
原文只写了「满转=死循环」，漏了这一支。判据组合：
```
编辑器进程 8 秒 CPU 增量 ≈ 0        ⇒ 挂起等待（不是在算，别按死循环处理）
Editor.log 零写入 > 5 min
日志末尾全是 "Thread was being aborted"（MailCacheManager / TGSOperationQueue / UdpDetector 之类）
                                     ⇒ 这是 **domain reload 掐后台线程**的标准 signature
netstat 查 DebugUtils 桥端口 21891  → **无监听**
                                     ⇒ 主线程没在跑 EditorApplication.update ＝ 阻塞确认
```
**成因（我这次的真实触发）**：用户正在 Unity 里手动跑 EditorWindow 工具，我同时从桥发了 `recompile`
（强制 domain reload），而之前 `git checkout` 的 prefab 重导可能还在飞
⇒ 编译 + 资源导入 + 我的 HttpListener 桥在 reload 期抢资源，撞死。

### 🔑 由此定的操作铁律：**人工操作 Unity 期间，禁止从桥发 reload 类指令**
`recompile` / `AssetDatabase.Refresh` / `EnterPlaymode` / `ExitPlaymode` **四个都会触发 domain reload**。
⇒ 要么「用户操作、我完全不碰桥」，要么「我全自动、用户不碰 Unity」，**两种模式不能重叠**。
让用户去 Unity 点东西之前，我必须先停止一切桥调用；用户说"好了"之后再恢复。

### ✅ 先用两条判据排除死锁，别一上来就当情形 C（2026-09-03 实战）
「Unity 卡了」不等于死锁。**30 秒能排除**：
```powershell
(Get-Process -Id <主编辑器PID>).Responding                      # True = UI 没冻结
(Get-NetTCPConnection -LocalPort 21891 -State Listen).Count      # 1 = 主线程还在跑 update
```
两条都过 ⇒ **情形 C 不成立**，去查日志尾部它在干什么，不要按死锁处置。
本次实测：`Responding=True` + 端口有监听 + CPU 增量 0.17s/8s（低但非 0）⇒ 不是死锁也不是死循环。

### 🔴 情形 D：**退 Play 的资源卸载能卡十几秒，像卡死但是正常的**（2026-09-03 实证）
日志 signature（三条连着出现就是它）：
```
Loaded scene 'Temp/__Backupscenes/0.backup'          ← 退 Play 恢复场景的标志
Unloading 395178 unused Assets / (233.1 MB)
Total: 16431.17 ms (... DeleteObjects: 16034.67 ms)  ← 卡的就是这一段
```
39.5 万个对象、**16.4 秒**全花在 `DeleteObjects`。这期间 Editor 无响应感但**在正常干活，别强杀**。
它前面那一堆 `NullReferenceException`（`PropMountCtrl.OnDisable` / `CameraOperateCtrl.OnDisable` /
`EvaluationService.OnDestroy`）是 X3 退 Play 的**常态析构噪音**，不是新 BUG、不用查。
副作用：Editor.log 会被这堆异常刷大（本次 9MB → 86MB），之后 `tail`/`grep` 更容易撞到旧错误，
判编译结果务必用日志 delta 法。

### ☠ 铁律补充：`ExecuteMenuItem` 也可能是 reload 类指令 —— 看它内部调什么
原铁律只点了四个（`recompile` / `AssetDatabase.Refresh` / `EnterPlaymode` / `ExitPlaymode`）。
**清单不全**：`ExecuteMenuItem` 本身无害，但它跑的脚本内部若调了下面这些，效果等同：
- **`PrefabStageUtility.OpenPrefab`** —— 打开 Prefab Stage 要求退出 Play Mode ⇒ **会把用户踢出 Play**
  （2026-09-03 本次：用户正在 Play 里看界面，我跑了个内部用 OpenPrefab 的 installer 菜单项，
  结果他被踢出 Play + 吃了上面那 16 秒卸载。日志里查不到 installer 自己的 Debug.Log，
  **因果只能从"OpenPrefab 要求退 Play"这条 API 语义 + 时间点吻合推断，不算直接证据**）
- `AssetDatabase.Refresh` / `ImportAsset`
- 任何触发脚本重编译的写 `.cs` 操作

⇒ **判据改成看副作用不看命令名**：从桥发任何指令前，先问「它会不会动 Play 状态 / 资产库 / 程序集」。
写 installer 类 Editor 脚本时，把「本菜单项会退出 Play」写进它的 doc comment。

### ☠ 铁律的另一半：「等用户退出 Play」**不是终点**，要主动轮到能跑为止（2026-09-03 白跑一轮）
铁律「人工操作 Unity 期间禁止发 reload 类指令」只说了**何时停**，没说**何时恢复**，我照字面执行踩了坑：

```
我：改完 installer 代码 → 查 isPlaying=true → 说「退出 Play 后告诉我」→ 停手等
用户：退出了 Play，重进 Play，截图问「看看呢」
结果：他看到的还是上一版效果（prefab 未更新），白跑一轮
```
**根因**：我把「告知用户」当成了交付终点。代码改了但没编译、装配脚本没跑，
**盘上的 prefab 还是旧的** —— 用户没有义务知道"还差两步"。

✅ **正确做法**：改完代码后自己轮询到可执行为止，落地并核对完再报：
```python
for i in range(N):                       # eval 是只读的，不触发 reload，可安全轮询
    if not isPlaying and not isCompiling: break
    sleep(6)
recompile → 等 → ExecuteMenuItem → 解 prefab 核对实际值 → 才向用户报
```
**判据：向用户报「可以看了」之前，必须已经解过 prefab / 查过运行时值确认新状态生效。**
「代码改好了，等你操作」只能当中间状态说明，不能当结论。

⇒ 与 [[feedback_report_real_state_not_almost_done]] 同源：**没落地就不算做完**，
差两步和差一步在用户那儿是一样的——都是"没变化"。

### ⚠️ 多个 Unity 同开会互相拖慢（先数一眼进程）
`Get-CimInstance Win32_Process -Filter "Name='Unity.exe'"` 里，**不带 `AssetImportWorker` 的才是主编辑器**。
本次同时开着两个不同工程的主编辑器（`C:\x3-project\client` 3.7GB + 某 worktree 0.74GB），
两个抢磁盘和 CPU。诊断「为什么这么慢」时这是常被忽略的一项；同时也提醒
**桥可能连的不是用户看的那个** ⇒ 先 `client.py editors` 核 `project_path`。

### 处置前先算「强杀会不会丢东西」（本次结论：不会）
逐项核：`.cs` 改动都已落盘（Unity 只是没编译）/ prefab 若是 `git checkout` 还原的则与 HEAD 一致 /
配置改动在别的仓。唯一代价＝Library 部分重导几分钟。**核清了再杀，别凭感觉。**

### 🪤 排除项：EditorWindow 的 `EditorUtility.DisplayDialog` 模态框症状与死锁**完全一样**
模态框阻塞主线程且**不写日志**、桥也会失联 ⇒ 0 CPU + 静默 + 端口消失，和上面判据一模一样。
所以下结论前**先让用户 Alt+Tab 扫一遍有没有被挡住/跑到副屏的弹窗**（自己写的工具带确认框时尤其要先排除这个）。

### 「改了资源，Unity 里能不能看到了？」——三行取证，别靠猜（2026-08-07 立）
改完磁盘上的 png/贴图后，Unity **不会自动**重导入（除非编辑器窗口重新获得焦点且开了 Auto Refresh）。判断有没有生效只看三个时间戳：
| 查什么 | 怎么查 | 判据 |
|---|---|---|
| 编辑器开着没 | `Temp\UnityLockfile` 存在？+ `Get-Process Unity` | 有 = 开着 |
| 资源改了没 | 目标文件 `LastWriteTime` | 你改动的时间 |
| Unity 导入了没 | `Library\ArtifactDB` 的 `LastWriteTime` | **早于资源 mtime = 还没重导入** |

- 实例：2026-08-07 改了 2 张头像（11:11 落盘），ArtifactDB 停在 08-06 17:24 → 判定「还没导入」，让用户切窗口 / `Assets > Refresh`(Ctrl+R) 即可。
- ⚠️**别自己从桥发 `AssetDatabase.Refresh`**——见上条铁律，人工在用 Unity 时禁发 reload 类指令；要发先跟用户确认他不碰编辑器。
- ⚠️ Project 面板小缩略图**看不出透明区问题**（超框/柔边/抠图残留），要判断得进 Inspector 放大看 Sprite 边缘，或在外部用带背景棋盘格的对比图看。
- ⚠️ 编辑器里看到 ≠ 真机看到：运行时还要**重建 AB**，跟版本那趟一起做，别为几张图单跑。

## 🔴 情形 E：**外部工具改了 .cs，Unity 不会自动感知 —— `recompile` 只重编缓存版本**（2026-09-09 亲手撞出来）

用 python / sed / Edit 等**编辑器外的手段**改了 `.cs` 后，直接从桥发 `recompile`：
Unity **不会读盘上的新文件**，它重编的是自己资产库里缓存的旧版本 ⇒ `hasErrors` 永远是旧结论，
照着改半天没有任何变化。

**判据（一眼识别，别再浪费两轮编译）＝ 报错行号与文件现状对不上**：
```
日志:  UIHeroInfo.AdvanceTab.cs(69,31): error CS0103: 'HeroClubUtils' does not exist
盘上:  grep -n HeroClubUtils <文件>  →  71:   ← 我在文件头插了 2 行 using，代码下移 2 行
       ⇒ 行号差值 == 我插入的行数 ⇒ Unity 读的是改动前的版本，这轮错误全是旧的
```
本次实测：连跑两次 `recompile`（63.9s / 72.4s）都返回 `hasErrors:true`，日志里 12 条错误
**行号全是 69/71 一动不动**，就是这个原因。

**正确顺序＝改盘 → `AssetDatabase.Refresh` → 才会重编**（Refresh 本身就触发编译，不必再 recompile）。
⚠️ Refresh 会触发 domain reload，桥会短暂断开（`WinError 10061 目标计算机积极拒绝`）＝**正常现象不是崩**；
判它有没有回来看 `netstat :21891` 恢复监听 + 进程 `Responding=True`。

### ✅ 判「编译到底过没过」的最轻判据（不触发 reload，秒回）
```bash
client.py eval --code "UnityEditor.EditorUtility.scriptCompilationFailed"   # false = 编译没失败
client.py eval --code "UnityEditor.EditorApplication.isCompiling"           # false = 编译已结束
```
**比 `recompile` 好用**：recompile 要 60-70s 且会触发 domain reload；这两个标志是 Unity 自己的权威状态、
零副作用。⇒ **诊断先用这两个**，只有确实要强制重编时才动 recompile。
（同理别只数 `tail -N | grep -c "error CS"`——N 取大了会捞进历史条目，取小了又可能漏；
 最稳是 `scriptCompilationFailed` + 「行号是否与盘上一致」两条一起看。）

### ☠ 本次连环误判复盘（三次，都因为没先确认「Unity 读到的是哪一版」）
1. 见日志有 error CS → 判「卡编译」。实际 `Responding=True` + CPU 0 增量 + **桥端口仍在监听** ⇒ 不是死锁，
   是编译错误挡 Play（情形 5），不是情形 C。
2. 见报错行号与文件对不上 → 判「旧残留、其实已修好」。**错**——那次 recompile 确实 `hasErrors:true`，
   5 个错误里有 3 个真被别人修好了、2 个是真错。**「行号对不上」只能证明日志陈旧，不能证明代码没问题。**
3. 修完加了 using 又判「应该好了」。**错**——没 Refresh，Unity 压根没读到我的修改（即情形 D）。
⇒ **铁律：任何「Unity 里编译/资源状态」的结论，先回答一句「Unity 现在读到的是哪一版文件」再下判断。**

### 🔁 复发提醒：`AssetDatabase.Refresh` 属于 reload 类指令
本次起因就是——用户正在 Play 模式玩，我为了让新拷进去的配置 `.bytes` 生效发了 `Refresh`，
触发重编译，把工作区里**原本靠旧 DLL 蒙着跑的半成品代码**（别人在途的专属互动改动）暴露出来，
表现成「突然卡编译」。本文情形 C 的铁律（人工操作 Unity 期间禁止从桥发 reload 类指令）**就包含 Refresh**，
再犯一次。⇒ **发 Refresh/recompile/EnterPlaymode/ExitPlaymode 前，先 `eval Application.isPlaying` 确认没人在玩。**

### 💡 顺带：配置 .bytes 拷进去后要不要 Refresh？
服务端走 `!gm ReloadGameServer` 即可，**完全不需要动 Unity**（server 的 `Resource/Assets/Res/Config/ProtoGen`
是 **Junction 指向 client 那份**，拷一次两边都吃到）。客户端要读新配置只需**退出 Play 重进**（bytes 是
TextAsset，Play 启动时加载），**不必 Refresh**。⇒ 本次那次 Refresh 是多余动作，是自找的麻烦。
5c. **编译错误可能来自别人刚落盘的未跟踪文件**（2026-09-14 挖孔案）：错误文件不在自己改动清单里时，先 `git status --short` 看它是不是 `??`（新建未跟踪）+ 看 mtime；是别人在途工作就只报修法不代改（一产物一 agent）。本次=ActivityMeta.FlashSaleBubble.cs 缺 `using cspb;`。

## 🧰 等 Unity 编译结果的监听写法（2026-09-14 三个后台监听被 OOM 杀后的定稿）
- Unity 开着时本机内存常只剩 4~5GB，**多个 grep 整份 Editor.log（几十万行、几十 MB）的 until 循环并跑会被系统按低内存杀掉**（本次 3 个一起没了）。
- 定稿写法：**只挂一个**、只盯 dll mtime：`base=$(stat -c %Y GameMainLogic.dll); until [ "$(stat -c %Y ...)" != "$base" ] || [ $SECONDS -gt 420 ]; do sleep 6; done`，结束再 `tail -n 400 Editor.log | grep -c 'error CS'`。别在循环里 grep 全日志。
- 判 Unity 有没有吃到改动：`grep -a -n "Start importing <文件>" Editor.log | tail -1` 的行号变了 = 导入了；dll mtime 变了 = 编过了；两者都要看（导入了但 dll 不动 = 编译排队/被 Play 模式推迟/有 error CS）。

## 🔴 情形 F：Play 中从桥 `set enabled=true` 一个 TFWText → 主线程直接挂死（2026-09-14 挖孔实机取证）
时间线：Play 登录 → `UIHelper.OpenActivityPanel` 开窗 ✓ → 截图 ✓ → 外部改 prefab 后 `AssetDatabase.Refresh`（Play 中，违铁律）✓ 居然没事 → `WndMgr.Hide("UIActvMainPanel",true)` + 重开 ✓ → 读 `TFWText.enabled` ✓ → **`invoke --member enabled --kind set --args true --target-instance-id <TFWText>` 之后桥不再回包**。
判据：`Responding=False` 持续 >6min、CPU ≈0.3s/s、**端口 21891 仍在监听且能 connect**（Listener 是后台线程，别拿它当"主线程活着"的证据——情形 C 的端口判据在这里失效）、Editor.log 仍有 Timer 线程心跳（SDKMail/TGS.Names），无 "Thread was being aborted"、无 Exception。
成因未定（候选：① Play 中 Refresh 让 prefab 重导挂起的 pending 操作与主线程 set 撞上；② TFWText.OnEnable 走本地化/字体重建在桥线程触发）。**处置**：停一切桥调用，让用户看 Unity（Alt+Tab 扫模态框）；不响应就强杀重开——本次盘点：prefab/cs 改动都已落盘并 push，Play 态无需保存，强杀零损失。
铁律再补一刀：**Play 模式取证只做「读 + 开窗 + 截图」，不改任何组件状态；要验 prefab 改动就退 Play 重进**。
- ✅ 强杀重开固定三步（2026-09-15 情形 F 处置实测）：① 先 `Get-CimInstance Win32_Process -Filter "Name='Unity.exe'"` 抄下 CommandLine（本机=`...\2022.3.61f1c1\Editor\Unity.exe -projectPath C:\x3-project\client`）② `Stop-Process -Id <pid> -Force`（Get-Process 查不到残留进程会 exit 1，不是失败）③ `Start-Process` 原样带参重开，就绪判据=`Responding=True` **且** 21891 端口 Listen（后台轮询，首开含 Library 重导按 12 分钟上限等）。用户授权后才杀，杀前把「落盘/已推」盘点写进汇报。

## 🟡 情形 D：**日志秒级在写 + 主进程 CPU≈0 = 在等自己派生的外部服务**（2026-09-21 X3 client 实战）
最容易和情形 C（domain reload 死锁）判反——**唯一区别就看 Editor.log 在不在写**：C 是日志静默，D 是日志秒级在涨。
本次现象：标题 `Importing (iteration 199) — busy for 2:32:13`，主进程 25 秒才吃 0.2s CPU，看着像挂了，实际全机 CPU 38%。

**元凶定位一行命令**——查 Unity 的子进程，别只盯主进程：
```powershell
Get-CimInstance Win32_Process -Filter "ParentProcessId=<unity pid>" | Select ProcessId,Name,CommandLine
# 本次命中：python .../TextureCompression/Python/recommend.py --serve   ← ASTC 压缩格式推荐服务
# 它 6 秒吃 16.5s CPU（≈2.7 核满转），主进程纯粹在排队等它
```
`[AstcRecommend] xxx.png -> 6x6（生效边 1280，耗时 4.7s）` 每张 **3~5 秒且串行** ⇒ 贴图多的项目一跑就是小时级。
**结论：主进程 CPU 低 ≠ 卡死。先问「它在等谁」，答案常在子进程里。**

### ⚠️ 配套修正两条「进度判据」（本次都差点判反）
1. **「Editor.log 在写」不等于「导入在推进」**——日志可能全是 AssetPostprocessor 的堆栈刷屏。
   真判据＝**尾部 N 行里 `Start importing` 的密度**：
   ```powershell
   $tail = (Get-Content $log)[-3000..-1]
   ($tail | Select-String '^Start importing' | Measure).Count   # 本次=2，即已被 ASTC 拖到近乎停滞
   ```
2. **Unity 2022 的 artifact 落在 `Library\ArtifactDB`（GB 级单文件），不是 `Library\Artifacts` 散目录**。
   查「最近有没有新产出」只看 Artifacts 目录会得到 **0 新增** 的假死结论（本次实测：Artifacts 10 分钟 0 新增，
   而 ArtifactDB/SourceAssetDB 一直在写）。判活性一律看这两个 DB 文件的 `LastWriteTime`。
3. 重复度参考：`Start importing` 总 42305 条 / 去重后 24407 个 ⇒ 平均每个资源被导 1.7 次（postprocessor 触发重导），
   **拿总条数比 meta 总数估进度会偏乐观**，要去重后再比。

### 附带：error CS 残留的时间线判法（印证正文 5b，本次又一实证）
日志 435 条 error（CS1061×336 + CS0117×99）看着吓人，全是假的：错误集中在第 8145~100949 行、**之后 7 万行零错误**。
判法＝**拿报错符号的盘上文件 mtime 对编辑器启动时间**：
```
Unity 启动 10:31 → 报 CConstCfg 缺 ACStageDurations / FunctionType 缺 Abyss
ConstCfg.cs mtime 14:47、FunctionType.cs mtime 14:42  ⇒ 字段是启动后才加的，错误必然是旧的
```
**「错误行号在日志中段 + 之后长段无错」本身就是残留的强信号**，别照着旧日志重复改代码。

### 附带：enum 成员重复不一定是你改坏的
本次见 `FunctionType.cs` 同一 enum 里 65 个成员重复（Abyss/Ship/SirenDungeon 各 2 次），
`git show HEAD:<path>` 一验——**仓库里本来就这样**，且日志里该文件从未报错。
⇒ 报「重复/异常」前先 `git show HEAD:` 对一次，区分「既存状态」和「本次改动引入」（同 [[feedback_reskin_inspect_compare_source_first]]）。

### 情形 D 的**根因**：一次巨型 pull 带进来几千个资源（2026-09-21 追查到底）
```
09:59  git pull origin dev_festival（距上次 pull 隔了 3 天）
         ⇒ 9822 files / 4,519,909 insertions，其中 client/Assets 下：
           png 1735 · meta 3363 · prefab 359 · mat 219 · mp4 223 · tga 52 · FBX 34
10:31  Unity 启动 → 首次 domain reload 结束("Loaded All Assemblies, in 27.9s")
16254  紧接着第一条 Start importing ⇒ 重导从开机就在跑，一路 7.5 小时
```
**判据**：`Editor.log` 里第一条 `Start importing` 的行号紧贴启动 reload（本次 16254/21万行），
＝开机即导；元凶去 `git diff --stat <上次> <现在>` 里找，看 `client/Assets` 下的资源数量。

> ☠☠ **我第一次把这事判成「改一个 .cs 触发了全量重导」，错了，记下这个坑**：
> 窗口标题的 `busy for 2:48:13` **会被 domain reload 重置**——14:47 改 .cs 触发编译，15:14 reload 结束，
> busy 计时器从那里重新起算。我拿 `Library\ScriptAssemblies` 的 mtime(15:14) 去对 busy 起点(15:13)，
> 看着严丝合缝，实则**两个都是同一次 reload 的产物，互相印证不了任何因果**。
> **`busy for` 只能读"距上次 reload 多久"，绝不能当"这轮重导跑了多久"**；真起点看日志首条 Start importing。
> **反证一步到位**：`Editor-prev.log`（上次会话）`Start importing` 只有 **354 条 / 去重 279**，
> 而那天同样改过 .cs ⇒ **日常改 .cs 根本不会全量重导**，别拿 asmdef 依赖链去硬套。

### 所以「以后还会不会」＝ 会，但只在**大 pull / 切分支**之后，不在日常改代码之后
- **会触发**：隔了几天的 pull、切分支、merge 大分支——凡是往 `Assets/Res` 里灌几百上千张图的。
- **不会触发**：日常改 .cs（有 Editor-prev.log 为证）。
- **预防**（唯一有效的一招，拉之前先看规模）：
  ```bash
  git fetch origin dev_festival
  git diff --stat HEAD origin/dev_festival | tail -1        # 几千 files 就是要重导了
  git diff --name-only HEAD origin/dev_festival | grep -c '^client/Assets/.*\.\(png\|tga\|FBX\)$'
  ```
  上千张图 ⇒ **别在要干活的时候拉**，挪到午饭前/下班前。

### 🔴 放大器：ASTC 桥的缓存是**纯内存**，偏偏在唯一需要它的场景必定为空
`AstcRecommendBridge.cs:699` 的 `sCacheDict` 是 `static readonly Dictionary`，全文件无 `File.WriteAllText /
SessionState / EditorPrefs`——**domain reload 即清空**。而触发全量重导的恰恰就是「程序集变→domain reload」，
⇒ **两个条件必然同时发生，缓存 100% 失效**，每张大图都要重新问 python 3~5 秒。
这就是「9-15 接入 ASTC 桥之后，同样一次改 .cs 的全量重导，从几十分钟变成 2.5 小时」的原因。
**可操作的改法**（缓存键已是 mtime+size+生效边，天然可持久化）：把 `sCacheDict` 落盘到 `Library/` 下一个 json，
reload 后先加载；急用时走 `Tools/Assets/检查压缩推荐环境` 确认桥状态，桥坏会自动回落
`TextureFormatPolicy.GetLegacyFormat`（owned=6x6、>1024 给 8x8）——**慢但不阻断**。

### 情形 D 的处置决策：**「能不能把这玩意删了」= 不能，且三条出路都堵死**（2026-09-21 决策记录）
被 2.5h 重导折磨时的第一反应是删掉元凶，**三个方案我都验过，全否**：

| 方案 | 否决理由 | 判据/出处 |
|---|---|---|
| 删 `Tools/TextureCompression/` | liaoqiang 09-08 `X3NEW-Compress 上传贴图的自动化压缩工作流` 的正式模块（7 个类+4 个 python，无开关），删了下次他提交又回来 | `git log -- <dir>` |
| 改任一 .cs 加开关 | 改 .cs 本身不触发全量重导（见上纠正），但**会插一次 26s 编译＋domain reload，清空 ASTC 内存缓存** ⇒ 已问过桥的图全部要重问，纯亏 | `AstcRecommendBridge.cs:699` |
| 杀 python 让桥失败、走自动回落 | 回落档＝`GetLegacyFormat`（owned=6x6、>1024 给 8x8）**≠ 推荐档**，不同就**写进 .meta** ⇒ 污染工作区 + 压缩格式与队友不一致、可能进包 | `CustomizeAssetPostprocessor.Texture.cs:351` |

> ☠ **元规则（可推广到一切长任务）**：正在被一个长任务折磨时，**先判断你的"修复"动作会不会重启这个长任务**。
> 本例里「删元凶 / 加开关」都要改 .cs ⇒ 触发 domain reload ⇒ **清空 ASTC 内存缓存，已跑的进度作废重问**。
> 唯一正解是等它跑完，再在下一个窗口修。

**判「回落安不安全」的量化口子**（别拍脑袋）：数脏 .meta 的增速
```bash
git status --porcelain -- '*.meta' | wc -l     # 本次 61 个，其中仅 10 个是重导期间(16:59~18:00)新写
```
⇒ ~10 个/小时 ＝ **绝大多数贴图重导后格式没变（幂等）**，所以「回落」的破坏面被严重低估过；
若强行走回落，这批幂等的会全部被改写。**脏 meta 增速低 = 越不该去动它**（反直觉，别搞反）。

**正确修法（留给下一个窗口，不是现在）**：`AstcRecommendBridge.cs:699` 的 `sCacheDict` 落盘到 `Library/` 下一个 json，
reload 后先加载。缓存键已是 `mtime+size+生效边`，天然可持久化。归属 liaoqiang，一句话说清即可：
「缓存只在内存、domain reload 就清空，而触发全量重导的恰恰就是 domain reload ⇒ 缓存在唯一需要它的场景 100% 失效」。
