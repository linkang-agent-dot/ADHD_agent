---
name: awm
description: 把编译、整轮测试等要几分钟以上的命令派到公司的 awm（agent worker mesh）worker 上跑，结果、日志、退出码像本机命令一样拿回来；接在 worker 上的 Android 手机与 iPhone（iOS 17+，macOS worker）也能借来跑真机测试；Android 还能按需看屏幕、截图、录屏和远程点按输入；iPhone（iOS 27+，macOS worker）也能看屏、录屏、单指点按和输入文字。也负责第一次用时安装与登录 awm，以及把这台电脑（连同接着的手机）加进 awm 当 worker。用户提到 awm、worker、“派到 worker 上跑”“远端编译/测试”“在手机/真机上跑”“看手机屏幕”“截图”“录屏”“远程操作手机”“把这台电脑加进来当 worker”，或者你要跑的构建/测试很慢、想并行、本机没有要用的手机，或用户要求“别占本机”“把编译挪走”“机器让出来”时使用。Use to offload builds, test suites and other long commands to awm workers, to run Android and iOS device tests on phones attached to workers, to inspect the screen, take screenshots, record video and send touch/key input to a phone, to install or log in to awm, to add this machine as an awm worker, and to keep the local machine free when the user asks for it.
---

# awm：把重任务派到 worker 上跑

awm 把当前仓库的工作区（包括没提交的改动）同步到一台 worker 上执行命令，输出实时回来，退出码就是命令的退出码。同一个工作区固定在一台 worker 上，之后只同步改了的文件，增量构建一直是热的。

本技能目录里的 `awm.json` 有协调器地址（`coordinator`），下面用 `<coordinator>` 指代。里面的 `fingerprint` 可选：有值时只认这张自签证书的指纹；没有时按系统信任的 CA 校验（协调器现在用的是公司签发的 `awm.tap4fun.com` 证书，所以通常没有这一项，命令里也不用带 `--fingerprint`）。

**每次开工先对齐一次**：`awm self-update`。幂等：已经是最新就一行 `awm <版本> is the released version`，落后就当场换成发布的最新版（几百毫秒；`awm` 命令不存在时跑“第一次用”第 2 步的安装脚本）。技能更新过之后尤其要跑——`npx skills add` 只解压文件、不会跑脚本，把程序拉到新版的入口就这一条。换上带自动升级的版本之后，平时每条命令收尾时会自己对一次版本，日常不用再管（见“第一次用”第 1 步）。

**紧接着看一眼技能版本**：`awm skill check`。不联网、一行结论。
- `ok` → 不管你，继续干活。
- 说某一份“不是这版 awm 带的” → **先把两个版本号告我（用户）**，再照它给出的命令刷：`awm skill sync --dir "<那个目录>"`（被 git 跟踪的那份要加 `--force`，那会让仓库多一个未提交改动，所以必须先问）。
- 说“技能比程序新” → 该跑 `awm self-update`，别刷技能。

`awm` 每条命令收尾也会提一句（同一个版本只提一次），那行提示就是让你去跑 `awm skill check` 的。

## 第一次用（自己做，不用先问用户）

1. **对齐版本**：`awm self-update`（上面“每次开工先对齐一次”那条；已经是最新就一行输出）。`awm` 命令不存在时先跑第 2 步。
   - **之后不用再检查**：带自动升级的版本会在每条命令收尾时自己对一次发布版本，比自己的新就当场换上（下一条命令生效；`AWM_NO_AUTO_UPDATE=1` 关掉）。所以“技能新、程序旧”会自己消失，“比版本号再决定装不装”这套不用再手工执行；仍然只有两个时候要动手：程序报 `incompatible-version`，或者 `--json` 里少了上面提到的字段（见“出错时”第一行）。
2. **安装（还没有 `awm` 命令时）**：
   - Windows：`powershell -NoProfile -ExecutionPolicy Bypass -File <本技能目录>/scripts/install.ps1`（装到 `%LOCALAPPDATA%\awm\bin\awm.exe`，加进用户 PATH）
   - macOS：`sh <本技能目录>/scripts/install.sh`（装到 `~/.local/bin/awm`，把这个目录加进 `~/.zprofile`）

   脚本先用 git 从 GitLab 上 awm 仓库的 `releases` 分支取程序（用你自己的 SSH 密钥或 Git 凭据，跟装这个技能时一样，不要令牌、不会弹提示），取不到再从协调器下载（有指纹就按指纹校验证书、没有就按系统 CA 校验）；两条路都核对 SHA-256。最后输出一行 JSON：`awm` 是完整路径，`source` 是从哪儿取的，`login` 是登录命令。当前这个终端的 PATH 不会更新：这次会话里一律用 JSON 给的完整路径调用 awm。以后要升级 awm：不用管——每条命令收尾时程序自己会对一次版本并换上最新发布（`AWM_NO_AUTO_UPDATE=1` 关掉）；想立刻升就跑 `awm self-update`。
3. **登录**：任何 awm 命令报 `not logged in` 时（或刚装完），运行
   ```
   awm login --json
   ```
   安装脚本已经把 `awm.json` 里的协调器记进了客户端配置，所以不用再带地址。只有连不上协调器、而报错里的地址和 `awm.json` 的 `coordinator` 不一样时（协调器换了机器），才用 `awm login <coordinator> --json` 换过去；`awm.json` 里还有 `fingerprint` 时在命令后加 `--fingerprint <fingerprint>`。它会打开浏览器。告诉用户：“浏览器里用公司账号登录，在确认页点‘允许’。”命令最多等 5 分钟。
4. **权限**：新账号默认就是 `developer`，通常登录后就能直接派任务。只有当登录结果里 `canSubmit` 是 false 时，才说明该账号被限制了、还没有派任务的权限：
   - 告诉用户他的姓名和员工 ID：`subject` 形如 `oauth.61`，61 就是员工 ID；`awm whoami` 也能直接看到（还会显示角色和证书剩余天数）。
   - 请他找 awm 管理员，在控制中心的“账号”页给他开 developer；管理员也可以用命令行 `awm user grant 61 --role developer`。
   - 授完立即生效，不用重新登录。不要反复重试登录。

## 派任务

- **什么值得派**：编译、整轮测试、要几分钟以上的命令，或者想同时跑几件事。几秒钟的命令在本机跑。
- **基本用法**（在仓库目录里）：
  ```
  awm run --json -- <命令> [参数...]
  ```
  - `--json` 每行一个事件：`start`（`job` 是任务号、`placement` 是放到哪台的原因）、`output`（`text` 是一段输出）、`summary`（`job.state`：passed、failed……）、`exit`（`code`）；还有 `info` 说明同步情况。不加 `--json` 时是普通输出。
  - 退出码：命令自己的退出码；124 超时（默认 12 小时，`--timeout 30m` 改）；125 awm 自身的问题；130 被取消。
  - 任务分给的那台在命令开始跑之前出了事（掉线、同步出错）：awm 自动换一台重跑一次，`awm run` / `awm wait` 接着跟重跑的那个，结果与退出码都是它的。这时任务号会变：`--json` 里是 `retry` 事件（`job` 是新任务号），或者又一个 `start`。之后 `awm verify`、`awm logs` 用最后那个任务号。
  - 命令跑着的时候那台掉了（state 是 lost），默认不重跑。编译、测试这类跑两遍没有副作用的长任务，加 `--retry-lost` 让它也自动换台重跑；会发布、上传、改外部系统的命令不要加。
  - 命令在 worker 上的工作区根目录执行，`--cwd <相对路径>` 换目录；环境变量 `--env KEY=VALUE`。
  - **在 Git Bash 里调用时**（Claude Code 的 Bash 就是它），`/c` 这样的参数会被改写成 Windows 路径，命令就不对了：前面加 `MSYS_NO_PATHCONV=1`，例如 `MSYS_NO_PATHCONV=1 awm run -- cmd /c "build.bat"`；在 PowerShell 里调用没有这个问题。
  - worker 是 Windows，cmd 输出的中文按系统代码页编码，回来可能是乱码：需要看中文时写成 `cmd /c "chcp 65001 >nul & <命令>"`，或者用 `pwsh -NoProfile -Command …`。
  - 拼 Windows 长命令时，`cmd /c "… & …"` 里不要再嵌 `\"…\"`（和 `for` 一起时 cmd 会解析错：整段静默不执行、退出码还是 0）；路径没有空格就不要加引号。提交前先用 `dir` / `echo` 单独试一遍拼出来的那半句。
- **长任务**：`awm run --detach -- …` 立即返回任务号；之后
  - `awm wait <任务号>`：跟着日志到结束，退出码同上（`--timeout 10m` 等到时还没完就退出码 3，任务照跑）；
  - `awm logs <任务号> --tail 200`、`awm status <任务号> --json`、`awm cancel <任务号>`。
- **并行（多个目标同时跑）**：要构建几个目标平台、跑几组测试时，不要一个接一个地等，**同时投**：
  1. 每个目标一条 `awm run --detach`，**各用自己的工作区名**（不同目标共用一份会互相覆盖、每次全量重编；不写 `--workspace` 时池只是把同时派的任务分开，不会替你按目标分类），用标签选平台：
     ```
     awm run --detach --workspace <仓库名>-win     --label os:windows -- <Windows 上的构建命令>
     awm run --detach --workspace <仓库名>-android --label os:windows -- <Android 的构建命令>
     awm run --detach --workspace <仓库名>-mac     --label os:darwin  -- <macOS 上的构建命令>
     ```
     每条立即返回任务号。自动标签有 `os:windows`、`os:darwin`、`arch:amd64`、`arch:arm64`、`worker:<名字>`；`awm workers` 看有哪些 worker。
  2. 再对每个任务号 `awm wait <任务号>`（可以放到后台同时等；或者轮流 `awm status <任务号> --json` 看 `state`），每个的退出码就是那个任务的结果。全部结束后逐个汇报，失败的用 `awm logs <任务号> --tail 200` 看原因。
  3. 一台 worker 同时跑几个任务看它的容量（`awm workers` 的 CAP 列），任务多于空位就排队；指名的工作区第一次落在哪台就固定在那台（增量构建是热的），不写时池按会话与提交挑一份。
  4. 没有能接的 worker（例如还没有 Mac）会立即报 `no-eligible-worker`：告诉用户，不要反复重试。
- **要机器上的环境**（Unity、cmake、JDK……）：先 `awm caps --cap unity` 看哪台有、什么版本；提交前想先看会落到哪台、为什么，用 `awm where --require …`（逐台说能/不能 + 原因，也可以加 `--label`/`--worker`；它是读不是锁，提交时还会再判一次）。也可以直接让协调器挑：`awm run --require 'unity^2022.3' --require 'cmake>=3.28' -- …`（写法还有 `cmake=3.29.6`、`cmake[generator=ninja]`）。版本号就是探针报的字符串：Windows 上的 Unity 是 Hub 目录名（`2022.3.62f2c1`），`^2022.3` 能匹配它，要精确到某个构建就写 `=2022.3.62f2c1`。名字没人装过、attrs 键没人报过会立即 422；在册但这会儿没有机器满足是 409（报错里列着各机器报的版本），不要猜着写。确实在等安装时加 `--wait --queue-timeout 30m`（这时连没报过的名字也排队等）。跑起来之后 `AWM_CAP_UNITY`（路径）、`AWM_CAP_UNITY_VERSION`、`AWM_CAPS_JSON` 已经在环境里。
- **取回文件**：`awm run --output 'build/logs/**' -- …`（可以多次给），结束后 `awm fetch <任务号> --to <目录>`。
- **用户说“别占本机”时**：能派的都派出去——编译、打包、cook、静态检查的全量、整轮测试；本机只留要人看着的交互、看画面、几秒钟内的检查，不要顺手在本机再编一遍兜底。要 GPU 的任务加 `--label gpu`（要先有 worker 配了这个标签，`awm workers` 看），要手机的用 `--device`。
- **在 A 台编译、到 B 台的手机上跑**（手机落在接了手机的 worker 上，那台不一定有构建工具）：用 `--input` 把前一个任务的产物直接交给后一个任务，不用取回本机。
  1. `awm run --detach --worker <构建机> --output '<产物目录>/**' -- <构建命令>`，得到任务号 A；
  2. 马上就可以 `awm run --device android --no-source --input A -- <跑测命令>`。它会排着等 A 跑完，产物按原来的相对路径解到工作目录（`--input A:<目录>` 解到子目录）；A 没通过，它就不跑、以 error 结束。
  - 产物大时，`--output` 只收真正要上手机的测试程序，别把整个 build 目录都收进来。
- **工具链的下载留在工作区里**：构建系统自己往工作区（例如 `.tools/`）下的东西跟着工作区留着，同一个 `--workspace` 下次 configure 直接复用；换个工作区名就是冷的、要重新下载。`AWM_CACHE` 只管任务自己临时装的工具。
- **指定机器**：`--label gpu`（要带这个标签的 worker）、`--worker node27`（就这一台）。`awm workers` 看有哪些 worker、忙不忙。
- **工作区**：默认名是仓库目录名（`D:/nexus` → `nexus`）。不写 `--workspace` 时同一个项目同时派的任务各用一份（见下一条）；**不同的构建目标/预设**（例如 windows 与 android）仍各起一个名字（`--workspace nexus-android`），免得在同一份里来回切换、每次都全量重编；新名字第一次是冷的。一次性实验任务可以加 `--ephemeral`，跑完自动清理工作区不留磁盘垃圾；批量清旧工作区用 `awm workspace prune --older-than 7d [--dry-run]`；排查集群/机器/手机健康用 `awm doctor`（或 `awm device doctor`）。
- **大仓库（带 LFS 或跟踪文件 ≥ 5 万，例如 Unity 工程）**：`awm run` 自动用“基线提交 + 改动叠加”同步（快照那行写着 `git sync: …`），只传 `git status` 报出来的改动；worker 上的工作区是真正的 git 检出，上个任务改坏的源码会改回、留下的未跟踪文件会删掉，`Library/` 这类被忽略的目录不动。所以**任务要留给下一个任务的东西放进被忽略的目录，或者用 `--output`/`--input` 传**，别放在仓库里没被忽略的位置。报 `LFS object … is not in the local LFS store` 时先 `git lfs fetch` 再试。`--sync full` 可以强制回到全量方式。**本机没有这个工程时**：`awm run --project <名字>`（池或工作区的名字，例如 `x22`）或 `awm run --repo <SSH 仓库地址>`，都可以加 `[--ref <分支|标签|提交>] -- …`，不用先 clone（awm 用你的 git 权限只取历史，LFS 内容由 worker 拿你借给它的临时令牌去 GitLab 下，Unity 锁定的 git 包替你拉好带过去；提交里的 `awm.json` 照样生效）。内容默认直接推给要跑它的 worker（快照那行写 `to worker <名字>`），连不上时自动经协调器（`to the coordinator`）；排查传输问题时 `AWM_NO_DIRECT=1` 强制走协调器。仓库根目录名很普通（例如 `workspace`）也不要紧：撞上别的仓库时 awm 会自动加仓库前缀；项目想要好认的名字，在仓库的 `awm.json` 里写 `"workspace"`。
- **并行不用换名**：不写 `--workspace` 时，同一个项目同时派的几个任务会各用一份工作区（`<名字>`、`<名字>.2`…，默认最多 2 份），满了排队（提交那一行按这个项目最近的任务估计要等多久，例如 `about 25 min`；`--json` 里是 `placement.waitSeconds`）；你（同一个 `AWM_SESSION`）连着派的任务回到上次那一份，先构建再测试照样接得上。只有确实要固定某一份时才写 `--workspace <那一份的名字>`；写了 `--workspace 新名字` 就是一个单独的、固定的工作区（一次一个任务）。
- **工具链**：worker 只管跑命令，任务要的编译工具由任务自己准备。下载到环境变量 `AWM_CACHE` 指的目录：每台 worker 一个，所有工作区共用、一直留着（清理也不碰），下次就不用再下。别的任务可能同时在用它：先下载到临时名，再改名成正式的名字。要管理员安装的东西（例如 VS 生成工具）或硬件（GPU）任务带不了，用 `--label` 挑有这些的 worker；手机用 `--device`（见下一节）。任务里还能用 `AWM_JOB_ID`、`AWM_WORKSPACE`、`AWM_WORKER`。
- **收尾交给 awm，不要另投清理任务**：任务结束、被取消（`awm cancel`）或超时时，worker 会把任务起的进程整组结束（后台进程、`adb logcat`、端口转发这类都算）；`--no-source` 任务的当前目录是临时目录，结束就删；手机那边的收尾见下一节。所以：
  - 文件写在当前目录（带源码的任务写在工作区里被忽略的目录），要带走的用 `--output`。不要写到 `~` 或别的工作区外的位置：那里 awm 不会清，只会越积越多，下一个用同一路径的任务还会撞上。
  - 后台进程直接作为命令的子进程起，不要脱离进程组（`setsid`、`os.setsid()`、`start_new_session=True`、自己做成守护进程），否则任务结束后它还活着。
  - 任务在排队时就被取消，什么都没跑过，不用补任何清理。
  - 不要为了收尾再投一个任务：不带 `--device` 的任务要占 worker 的空位，可能排很久；晚跑起来还会误伤后来用同一台手机、同一个路径的任务。
  - 一直占着手机的会话型任务（例如远程控制）在控制端断开后要几分钟内自己退出，别空占手机。
- **汇报结果之前**：`awm verify <任务号> --json` 核对本地工作区是不是还是任务跑的那份代码：`matches` 为 true（退出码 0）才说明结果代表现在的代码；false（退出码 1）时 `files` 列出之后改过的文件。
- **查历史**：`awm ls --json`（最近的任务），`awm ls --workspace nexus --state failed`。

## 派到手机上（Android 真机）

手机用 USB 接在 worker 上，由 worker 借给任务：一个任务独占一台，跑完自动还回去。

- **看屏、截图、录屏：由 agent 自己判断用哪种**。没有固定流程，按任务需要选，别为了“走一遍”而多做：
  - **截图**：`awm device screenshot <serial> [--out 文件]`，一张 PNG。适合快速确认当前界面、断言 UI 状态、留前后对比证据；最轻，随时可截。
  - **录屏**：`awm device record start <serial>` 开录（返回 id），跑完 `awm device record stop <serial> [id]` 收尾，`awm device record ls <serial>` 看列表，`awm device record get <serial> <id> --to out.mp4` 下载。适合复现时序、动画、崩溃、性能抖动、说不清“怎么变成这样”的问题；`recordings` 默认保留 7 天，单段最长 30 分钟或 2 GiB（谁先到算谁），没有会话时会自动起一路，任务运行中也能录。**start 之后要 stop**：会话意外结束时协调器只能把记录标成 interrupted，尾部可能不完整。录制中设备旋转、画面尺寸变了，这一段会自动收尾（前面的部分仍可播），要接着录就再 start 一次；协调器录制目录少于 5 GiB 时 start 会被拒绝。
  - **实时看屏**：`awm device view <serial>` 只打印 `https://<协调器>/ui/devices/<serial>`，是给**人**在浏览器里看的（Chrome/Edge，WebCodecs）；agent 自己看不到 canvas。需要“实时”时，agent 用循环截图（例如每 1–5 秒一张）而不是开浏览器。
  - 任务失败/超时时，worker 已经自动收 logcat 和一张截图到 `awm-device/`；先看这些，不要无条件重复截。只有需要额外角度、录下过程、或者失败产物不够时再自己截/录。
  - 权限：截图/看屏要 `devices.view`，录屏要 `devices.record`，点按输入要 `devices.control`；developer 及以上角色默认都有（viewer 只有 view）。没有权限时命令会明确报 403，不要猜。
- **点按/滑动/按键/输入/滚动/旋转**：`awm device tap|swipe|key|text|scroll|rotate <serial> …`（会借一个短租约，需要 `devices.control`；别人在控时加 `--takeover`，要连着点很多下可以 `--lease <id>` 复用控制权）。中文/emoji 文本走剪贴板粘贴，不需要额外参数。
  - **屏幕熄了会自动唤醒**：投之前先看亮屏/锁屏，熄着就点亮再点，输出里会写 `(the screen was off; woke it first)`。所以“手机自己睡过去了”不再是一次性的坑。
  - **投不进去会直接报错，不会假成功**：命令成功只代表点真的注入了；停在**密码锁屏**上会报 `input-not-delivered`（远程输入解不开锁，要人解锁），这时别再重试同一个点，先告诉用户。
  - **成功之后仍要用截图（或 `awm device diff`）确认界面真的变了**：接口 200 只说明投递了，界面被冻结弹窗/卡住的进程吞掉时画面不会动。
- **按控件点按（推荐，比坐标稳；仅 Android）**：先 `awm device ui <serial>` 看 UI 树（`*` 是可点节点，行尾是 class），再 `awm device tap <serial> --text "登录"` / `--id id/login` / `--desc "搜索"`，`--index 0` 选第几个匹配；文本/content-desc 默认“包含、忽略大小写”，id/class 支持全名或后缀。等界面出现某元素用 `awm device wait <serial> --text "首页" --timeout 15s`（最多 30 秒，500ms 轮询）。iOS 没有 uiautomator，只能用 `tap <serial> <x> <y>` 的视频坐标。
  - **坐标是视频坐标，不是截图像素**：`awm device tap <serial> <x> <y>` 的 x,y 按镜像画面算（一般 1280 宽，`awm device view` 里鼠标点的就是那个），拿 `awm device screenshot` 的设备像素（例如 2316×904）直接填会被 400 挡住并告诉你镜像尺寸。要换算就乘 `镜像宽/设备宽`，更省事的是用 `--text/--id`。
- **截图对比**：`awm device diff before.png after.png [--threshold 0.001] [--out diff.png]`，输出变化比例和包围盒；阈值默认 0.1%，`--out` 把变化像素标红。
- **MCP**：支持 MCP 的 agent 可以直接把 `awm mcp` 配成 stdio server，用 `cluster_doctor`、`device_list`、`device_apps`、`device_clean`、`device_screenshot/device_ui/device_tap/device_wait/device_swipe/device_text/device_key/device_record_*`、`job_bundle`、`screenshot_diff`，不用拼 CLI。**有 shell 就用 CLI；只有 MCP 工具、没有 shell 时才用 MCP；同一件事不要两套混用。**
- **失败包**：`awm bundle <job> [--out job.zip]` 下载 zip，含 `job.json`、`job.log`、`outputs/`（截图/录屏/logcat/`ui.xml`）；任务失败时 worker 已自动收 `awm-device/ui.xml`。
- **浏览器里实时操作**：打开 `awm device view <serial>` 打印的地址；拿到控制权后可以点击、滑动、按键、输入。手机正在跑任务时也能看/控，不会取消任务；控制权被别人拿走时页面会提示，可以点“接管控制”。scrcpy 起不来时自动降级成 1fps 截图，只能看不能控。看屏会话期间手机不会自动熄屏（worker 会把息屏时间临时拉长，最多 30 分钟），关掉会话就恢复原设置；页面顶部会提示“屏幕刚才是熄着的/停在密码锁屏”，看到后者要人解锁。
- **常用组合（按需，不是必做）**：
  ```
  awm devices --json                                  # 先看 serial / 状态
  awm device screenshot <serial> --out before.png     # 看一眼 / 留证（serial 照上面的输出填）
  awm device record start <serial>                    # 开始录
  awm device tap <serial> 540 1200                    # 操作（x,y 是视频坐标，不是截图像素；能选控件就用 --text/--id）
  awm device record stop <serial>                     # 收尾
  awm device record get <serial> <id> --to run.mp4    # 取回
  ```
  录屏和截图都不要求设备空闲；任务正在跑时也可以做，只是会多占一点手机和 worker 的资源。
- **看有哪些手机与存储空间**：`awm devices`（`--json`）。列表中 `STORAGE` 列直接给出每台 Android 手机 `/data` 的剩余与总空间（例如 `18.4G/128G`，带 `(!)` 表示触发了低存储保护），不用逐台 `adb shell df`。**等设备的任务不必自己对照**：`awm status <任务>` 会多一行 `waiting`，直接说在等哪台、那台现在什么状态、被哪个任务占着多久（`--json` 里是 `deviceWait`）。`STATUS` 是 `ready`（空闲）、`busy`（有任务在用，`JOB` 是任务号）、`asleep`（灭屏，任务开始前和看屏/点按会话期间 worker 会唤醒并保持亮屏）、`locked`（锁着：有密码时要人解锁，要屏幕的测试会失败）、`low-battery`（电量过低回充保护中）、`low-storage`（可用存储 `<4 GiB` 暂停通配派单，清理恢复到 `>=8 GiB` 后自动解除）、`unauthorized`（手机上还没点“允许 USB 调试”）、`disconnected`、`disabled`（停用，`NOTE` 是原因）、`quarantined`（连续 3 次任务没跑起来（state=error）后自动隔离 15 分钟，`awm device enable` 可提前清掉）。设备以序列号为身份，换机器插着只改宿主，备注与停用保留。
- **派任务**：`awm run --device <选择> -- <命令>`。
  - `--device android`：任意一台（优先健康、充裕空间的设备）；`--device "android,min-storage:10G"` 要求设备至少具备 10 GiB 剩余空间；`--device model:SM-G9910`、`--device "sdk:34,manufacturer:samsung"`（逗号分开，都要满足，不分大小写）。可用的键：`serial`、`model`、`manufacturer`、`release`（Android 版本）、`sdk`、`abi`、`soc` 与 `min-storage`，`awm devices --json` 的 `labels` 列出每台的值。
  - **手机不是分给某个人或某个会话的**：每个任务单独挑一台此刻空闲、匹配的机，上一个任务用过哪台不影响下一个；那台此刻被别人占着也不用等它，下一个任务自然会挑别的。只有 `serial:` 会把任务钉在一台上。
  - **`serial:` 是点名，不是“优先”**：写了 `--device serial:<序列号>` 就只等那一台，它被别人占着就一直排队，别的手机再空也不会派给它；`awm rerun` 原样照搬这条选择、改不掉，要换就得 `awm run` 重投。只有非要那一台（复现某台的现象、那台上留着旧包）时才写，其余用 `--device android` 或 `model:`——要的只是“一台能跑的同类机”就别点名。写之前先 `awm devices` 看那台是不是 `ready`。
  - 任务里 `ANDROID_SERIAL` 已经指向分到的手机，`adb` 不用加 `-s`；PATH 最前面就是 worker 的 adb（`AWM_ADB` 是它的完整路径）。项目自己的工具用别的 adb 时，版本要与它相同（`adb version` 的 1.0.41），否则会把 worker 的 adb 服务端换掉，同一台机器上其他手机任务会断线；同样的道理，任务里不要 `adb kill-server`、`adb reconnect`。
  - 构建要在这台 worker 上做（手机接在哪台，任务就在哪台跑）。不写 `--workspace` 时 awm 会在接着手机的那台用（或新开）一份工作区；写了 `--workspace` 固定的那个已经落在别的 worker 上、那台又没有匹配的手机时，提交会报 `no-matching-device` 并说明手机在哪：加 `--move` 或去掉 `--workspace`。
  - 任务结束后 worker 收尾：卸掉这次任务新装的应用（手机上原来就有的不碰），清掉这次在 `/data/local/tmp` 新放进去的临时文件，删掉这次加的 `adb forward` 与 `adb reverse`。要留着装的应用：`--device-keep-apps`（worker 仍会将其记入应用账本，默认保留 24 小时，或在空间低于水位时按最久未用自动淘汰；若出现漏卸或覆盖升级旧包也会由空闲自愈清理）。
  - **排查与清理手机存储**：`awm device apps <serial>` 列出第三方应用占用与托管状态；`awm device clean <serial> [--dry-run] [--all-managed] [--prefix com.tap4fun.] [--target-gb 20]` 触发缓存回收（`pm trim-caches`）、过期安装会话/临时文件清理及旧测试包卸载。管理员还可通过 `awm worker config <名字> --android-cleanup-prefix com.tap4fun. --android-keep-apps-ttl-hours 24 --android-storage-low-gb 12 --android-storage-target-gb 20` 配置机房测试机的托管前缀与空闲清理水位。
  - 任务失败或超时：worker 收任务开始以来的 logcat 和一张截图，放进产物的 `awm-device/`，`awm fetch <任务号> --to <目录>` 取回来看。
- **并行**：每台手机同时只跑一个任务。要在几台手机上同时测，就投几个 `--device android` 的任务（不写 `--workspace`：池会给每个任务分一份，落在接着手机的那台）；手机都忙时后来的任务排队，`awm status` 显示 `queued (waiting-device)`。点了名的任务一样排队，但它只等那一台：`waiting` 行写着哪台、被谁占着（见上一节的 `serial:`）。手机上的任务不占 worker 的容量：容量 1 的机器也能几台手机同时跑，容量被构建占满时空着的手机照样接任务。
- 没有匹配、能用的手机（没接、没授权、停用或隔离了）时提交马上报 `no-matching-device`，消息里有每台匹配的手机的状态：把原因告诉用户，不要反复重试。

## 派到 iPhone 上（iOS 17+，macOS worker）

跑任务要 iPhone 接在 **macOS worker** 上（`devicectl` 来自 Xcode 15+），手机要开开发者模式、在弹窗里点信任。任务调度支持 iOS 17+；看屏、录屏、点按、按键与输入文字要 **iOS 27+** 且 worker 装了 `pymobiledevice3` 11.56.0。没有音频；失败时只有进程快照、没有 logcat 式的诊断包。

**Windows worker 也能接 iPhone**（只列设备、看屏、点按，不能跑任务、不能录屏）：装 iTunes/Apple Devices + `pymobiledevice3`。iOS 27+ 与 macOS 一样是视频流；**iOS 17–26 是每秒一张的截图**，可以点按、输入文字，但画面卡，别据此判断动画或性能；iOS 16 及以下只能看。

- **看有哪些 iPhone**：`awm devices`。`ready` 之外的 `developer-mode` 表示手机上没开开发者模式（去 设置 → 隐私与安全性 → 开发者模式），`unauthorized` 表示还没信任这台 Mac。
- **派任务**：`awm run --device ios -- <命令>`，也可以 `--device "ios,model:iPhone 16 Pro"`（设备键同 Android）。选择器里只能有一个平台，`android,ios` 会报错。
- **任务里**：`AWM_DEVICE_SERIAL` 是 UDID，`AWM_DEVICE_PLATFORM=ios`；`AWM_XCRUN`、`AWM_DEVICECTL` 是工具路径，PATH 最前面是 xcrun 的目录。装包、启动、看日志都用任务自己的命令，例如：
  ```
  xcrun devicectl device install app --device "$AWM_DEVICE_SERIAL" path/to/app.ipa
  xcrun devicectl device process launch --console --device "$AWM_DEVICE_SERIAL" com.example.app
  ```
  要 console 输出就用 `process launch --console`；Xcode 16.2 的 devicectl 没有 `device log stream`，别照抄网上的写法。
- **看屏/录屏/点按/输入**：`awm device view <serial>` 打开网页，单指点击、滑动、左边缘右滑返回、主页/音量/电源键可用，`awm device tap/swipe/key/text`、`awm device screenshot`、`awm device record …` 也行（用法同 Android）：
  - 画面优先走 Mac 自带的 USB 屏幕采集（H.264，能录屏）。**采集期间手机状态栏显示 9:41、满格满电**，截图里也是：这是 iOS 自己的行为，不是测试对象出了问题，别据此判断时间或电量。
  - 采集用不了时（那台 Mac 还没人点过授权、有任务正占着这台 iPhone）画面退回 CoreDevice 的流（HEVC，Safari 或 macOS 上的 Chrome 能解，Linux Chrome 通常不行），这时录屏会报不支持。worker 详情页的“USB 屏幕采集”写着是哪种情况；要人去 Mac 前点“允许”时告诉用户，别反复重试。
  - `awm device text` 一律走剪贴板 + ⌘V，原样到达（不经过手机的输入法：测试机多半开着拼音，逐键敲 `a` 会变成“阿”），会覆盖手机剪贴板；`key` 认 `enter`、`del`、`tab`、`escape`、`space`、方向键（走虚拟 HID 键盘）和 `home`、`back`（左边缘右滑）、`volumeup`/`volumedown`、`power`。
  - 发过按键或文字后，这次看屏会话里手机当作接了实体键盘，**屏幕键盘不再弹出**：回车、删除用 `key` 发，别去点屏幕上的键。会话结束就恢复。
  - **iOS 的坐标点按与滚动**：`device tap` 只支持 `<x> <y>`（视频坐标，和 Android 一样）；`--text/--id/--desc` 依赖 uiautomator，是 Android 专用。`scroll` 在 iOS 上用一段短拖动模拟，方向和 Android 一致。serve-web 没起来或中途退出时，`swipe/key/text/scroll` 会回 409（会话 `viewOnly`），不会假成功。
  - worker 上要装验过的版本：`python3 -m venv ~/pmd3 && ~/pmd3/bin/pip install 'pymobiledevice3==11.56.0'`（别用 `-U`；worker 会自动找 `~/pmd3/bin`，也可以 `--pymobiledevice3` 指定）。
  - 镜像不独占设备，任务跑着也能看；但开始 USB 采集会让 iPhone 重新枚举 USB、断掉它已有的连接，所以任务占着手机时看屏不走采集。worker 的 Xcode 比手机系统旧时（例如 Xcode 16.2 接 iOS 27），同一台 iPhone 上跑 devicectl 任务时点按可能失灵。
- **收尾**：任务开始前 worker 会记下设备上已有的应用，结束后只卸掉这次新出现的 bundle（任务只是更新原有应用时不卸）；`--device-keep-apps` 可以保留。任务结束时出现 `cannot list the device's apps` 告警，说明那台 worker 的 Xcode 认不了这部手机的系统（Xcode 16.2 接 iOS 27 就是这样），任务装的应用会留在手机上：告诉用户是哪台 worker、哪部手机，不要反复重试，也不要自己去升级那台的 Xcode。任务失败时产物里有 `awm-device/processes.txt`（进程快照），没有崩溃日志。
- **并发与排队**：和 Android 一样，一台设备同时一个任务，不占机器的容量；提交时没有可用设备就 409 `no-matching-device`。

## 远程桌面到 Windows worker（用户要“上去看一眼”时）

远程桌面按机器授权：**只有这台机器的管理员名单里的人能连**。名单在控制中心的 worker 详情页“远程桌面”卡片里；一个管理员可以管多台，viewer 也可以被加为某台机器的管理员，和全局角色不冲突。

1. 先看能不能连：worker 详情页显示“可连接”，并给出 `awm rdp <名字>`。不能连时卡片上直接写原因（没开远程桌面、家庭版、不在线、数据端口没开）。
2. 在**用户自己的电脑**上运行：
   ```
   awm rdp <worker>
   ```
   它会开一条只在本机回环的隧道、生成临时 `.rdp` 并拉起 Windows 远程桌面（mstsc）；用你自己的 Windows/域账号登录。关掉 mstsc 窗口或 Ctrl+C 结束。
   - `--no-open`：不自动拉起 mstsc，只打印 `.rdp` 路径和本机端口。
   - `--port N`：指定本机监听端口（默认随机）。
   - 生成的 `.rdp` 带 `authentication level:i:0`（本次连接不校验服务器证书）：worker 的 RDP 证书是机器名，而隧道连的是 `127.0.0.1`，NLA 下名字不匹配会报 `0x80004005`。域内机器登录时账号写 `域\用户名`，密码是域密码（不是 PIN）。
3. 主机端要求 Windows Pro / Enterprise / Education（家庭版没有远程桌面服务端）；Win10/11 只允许一个 RDP 会话，连进去会把控制台上的用户挤下线（任务在 session 0，不受影响，但窗口里看不到任务进程）。awm 不存密码；域外机器要先把账号加进 `Remote Desktop Users`。
4. 报 403、消息里有 `limited to that machine's admins`：你不在名单里，让这台机器的管理员在卡片里加你（或请全局管理员加）。报 409：按 message 处理——没开远程桌面、家庭版、worker 不在线、数据端口没开。隧道只拨 worker 自己的 `127.0.0.1:3389`，不能当跳板连别的机器。

## 出错时

| 现象 | 怎么办 |
|---|---|
| `--json` 里少了本说明提到的字段、或者报 `400 incompatible-version … upgrade awm` | 你的 awm 比技能旧：`awm self-update`（不行再跑“第一次用”第 2 步的安装脚本）。旧程序对不认识的字段是**静默丢弃**的——别把这个当成“没有这个功能”，也别去改/猜 `--json` 的解析。 |
| 本说明里没有的命令（`awm skill …` 之类），或者行为跟这里写的不一样 | 反过来：程序比技能新（技能没跟上）。`awm skill ls` 看装着的版本，`awm skill sync` 刷一遍；`awm skill show \| head -40` 能看程序里那份的原文。 |
| 任务一直停在 `waiting-lock`，日志最后是 `[awm] waiting for external lock …` | 这台 worker 上有别的程序占着构建锁（例如别的构建工具、残留进程拿着 `node.lock`）。告诉用户是哪台；急的话 `awm cancel` 后换一台重投：`--move --worker <另一台>`（那边是冷构建），或者换一个 `--workspace`。不要在本机兜底跑整轮。 |
| `home-offline` | 工作区所在的 worker 不在线。等几分钟再试，或加 `--move` 换一台（那边是冷构建）。 |
| `home-mismatch` | 工作区已经落在别的 worker 上，你却用 `--worker` 指定了另一台。可以加 `--move` 搬过去（那边是冷构建），或者去掉 `--worker`，或者换一个 `--workspace`。 |
| 排着的任务以 error 结束（退出码 125），消息是 `workspace "…" lives on …; add --move …`（或者缺标签、没有能用的手机），后面跟着 `job … took the workspace there` | 排队期间，同一工作区的另一个任务先把工作区带到了别的 worker 上，常见于同时往一个新工作区投了几个指定不同 worker 的任务。这不是 awm 坏了：并行时各用自己的 `--workspace`；确实要去那台就加 `--move` 重投。 |
| `missing permission jobs.submit`、HTTP 403 | 没有派任务的权限，见“第一次用”第 4 步。报错末尾写着你的员工 ID 和角色。 |
| `not logged in`、HTTP 401 | 令牌没了或作废了，重新 `awm login --json`。 |
| 连不上协调器（退出码 125，报错里有 `dial tcp`、`refused`、超时） | 先看是不是协调器换了地址：报错里的 `https://主机:端口` 和本技能 `awm.json` 的 `coordinator` 不一样，就按 `awm.json` 重新登录（`awm login <coordinator> --json`，同“第一次用”第 3 步），再重试刚才的命令。地址一样，就是协调器停了或网络不通：把错误原文告诉用户；急的话在本机跑。 |
| 证书指纹不对 | `awm.json` 里还写着 `fingerprint`，而协调器换了证书或地址（现在用的是公司签发的证书，通常不该有这一项）：重装技能，不要跳过校验。 |
| 报错里有 `certificate has expired` | 协调器证书过期了：让管理员跑一次 `renew-cert.ps1`（或等每周的计划任务），它只是覆盖证书文件，不用重启。`awm whoami` 会显示还剩几天。 |
| `worker-pending` | 指定的 worker 还在等启用，换一台或请管理员启用它。 |
| `bad-input` | `--input` 的任务不存在、没通过、没有产物（构建时忘了 `--output`），或者产物已过期（留 3 天）：重跑那个任务再交。排着等的期间它没通过，后一个任务会以 error 结束（`not run: input job … ended failed`）。 |
| 任务停在 `queued (waiting-device)` | 先看 `awm status <任务>` 的 `waiting` 行（`--json` 里是 `deviceWait`），它点名在等哪台、那台为什么派不下去：`busy` 是正被 `job` 占着（等它跑完，几十秒到几分钟，不用重投）；`locked` 要人解锁、`unauthorized` 要在手机上点“允许”、`disconnected` 是拔了、`quarantined`/`disabled` 看 `NOTE`；`worker-offline`/`worker-draining`/`worker-unapproved` 是机器那边的事；`worker-updating` 是那台在自动升级、等它手上的任务跑完重启（一般几分钟，不用重投）；`worker-mismatch`/`other-worker`/`workspace-elsewhere` 是这条任务挑不上它（后两个看 `--worker`、`--move`）。`awm devices` 里一堆 `ready` 却还排队，多半就是 `deviceRequest.labels` 里有 `serial:` 点名了；并非非要那台就 `awm cancel`，换 `--device android`（或 `model:`）重投。 |
| `no-matching-device` | 没有匹配、能用的手机：看消息里各台的状态（`unauthorized` 要在手机上点“允许”，`disabled` 是被停用了，`disconnected` 是拔了），或者手机在别的 worker 上（加 `--move`）。 |
| `input-not-delivered`（HTTP 409） | 这次点击没投进设备：最常见是停在了**密码锁屏**（远程输入解不开），或者镜像会话已经断了。先 `awm device screenshot` 看一眼，锁着就请人解锁；不要让 agent 反复重试同一个坐标，也不要把它当成“点上了”。 |
| `bad-coordinates`（HTTP 400） | `device tap <x> <y>` 用的是**视频坐标**（一般 1280 宽），你填了 `device screenshot` 的设备像素。按镜像尺寸换算，或者改用 `--text/--id`。 |
| 小米手机上 `INSTALL_FAILED_USER_RESTRICTED` | 手机的开发者选项里没开“USB 安装”（还要在手机上点确认）：告诉用户去开。 |
| 装包停在华为/荣耀的「已了解此应用未经检测…」「继续安装」 | awm 会自动勾选并点「继续安装」/「仍然安装」，不用管；停在**滑块安全验证**或荣耀**安全模式**页时只能人工点一下（守护会停手并在日志里说明，别反复重试）。 |

## 把这台电脑加进来当 worker（用户要求时才做）

不需要登录，也不需要令牌。加进来之后先是“待启用”：有管 worker 权限的人启用后才开始接任务。

1. 装好 awm（见“第一次用”第 2 步）。
2. 选根目录：本机最快、剩余空间够的盘（工作区与缓存都放在这里，至少留几十 GB），例如 Windows 的 `D:/AWM`、macOS 的 `~/awm/worker`。worker 名默认就是这台电脑的计算机名（大写、点、下划线都原样保留），不用给；真要换才用 `--name`（字母、数字、点、下划线、连字符）。
3. 加入：
   ```
   awm worker join --root <根目录> [--label <标签>]...
   ```
   协调器地址不用给：默认用本机 awm 配置里的，没配置就是公司协调器 `https://awm.tap4fun.com`。`awm.json` 里还有 `fingerprint` 时加 `--fingerprint <fingerprint>`；没有就按公司证书的 CA 校验。
   标签写这台机器能提供、任务会按它挑 worker 的东西（例如 `gpu`），没有就不写。报 `name-taken`：这个名字已经有 worker 在用，换一个 `--name`。

   这台机器接着 Android 手机、要借给任务用时加 `--android`（worker 在 PATH、`ANDROID_HOME` 与 SDK 的默认目录里找 adb；别处的用 `--adb <路径>`）。已经加入的 worker 由管理员远程打开：`awm worker config <名字> --android on`。手机要：打开 USB 调试并在手机上点“允许”；不设锁屏密码；打开“充电时保持亮屏”；小米还要打开“USB 安装”。最好是专门的测试机：能派任务的人都能在上面装应用、跑命令，失败时的截图与 logcat 会带回给派任务的人。
4. 开机自启：
   - Windows：要管理员权限，会弹一次 Windows 的确认，先告诉用户“会弹一个管理员确认，请点‘是’”，再运行
     ```
     powershell -NoProfile -Command "Start-Process -Verb RunAs -Wait -FilePath '<awm 的完整路径>' -ArgumentList 'worker','install','--root','<根目录>'"
     ```
     它注册一个开机启动的计划任务（以当前用户、最高权限运行）并立即启动 worker。
   - macOS：`awm worker install --root <根目录>`，不要管理员权限。它注册 launchd 的用户代理：用户登录后启动、退出后自动拉起。用户代理要有人登录才跑：专门当 worker 的 Mac 要开自动登录（系统设置 → 用户与群组），告诉用户这一点。

   之后 `awm workers` 里能看到这台，状态带 `(pending)`。开机启动的是启动器：这台 worker 以后跟随协调器发布的版本自动升级，不用再手动换程序。
5. 告诉用户：“已加入，worker 名是 `<名字>`，现在是待启用；请 awm 管理员在控制中心点‘启用’，或在协调器主机上运行 `awm worker enable <名字>`。启用前不会接任务。”并提醒：这台电脑会以当前用户的身份运行别人派来的命令、能看到别人任务的代码。
6. 不想再当 worker：`awm worker leave --root <根目录>`（等手上的任务跑完再注销），再运行 `awm worker uninstall` 去掉开机自启（Windows 上要管理员权限）。

## 退出

`awm logout` 作废自己的令牌（配置里留着协调器地址，下次直接 `awm login`）。

## 说明

- worker 有 Windows 与 macOS（`awm workers` 看各台的系统；派到 Mac 用 `--label os:darwin`）。
- **从 Windows 派到 Mac 时**：worker 上的文件就是你本地工作区的原样。
  - git 里标了可执行（`100755`）的文件，在 Mac 上是可执行的；还没提交的新脚本，或者在 Windows 上没设可执行的，在 Mac 上不能直接 `./x.sh`，用 `sh x.sh`，或者先 `git update-index --chmod=+x x.sh`。
  - Windows 上按 CRLF 检出的脚本到 Mac 上也是 CRLF，会出怪错（`$'\r': command not found`、`bad interpreter`）：仓库的 `.gitattributes` 里把脚本设成 `eol=lf`（例如 `*.sh text eol=lf`）。
- 派出去的任务在 worker 上以那台 worker 的账号运行，worker 能看到任务的全部输入：不要把密钥写进命令行或工作区。
- **技能内容编在程序里**：`awm skill show` 打的就是程序自带的那份（和协调器 `/skill/awm.zip` 同一个来源）。本机装着的副本可能比它旧——`awm skill check` 说清是哪一份、差多少、怎么刷；`awm skill ls` 列出所有副本与状态；`awm skill sync` 刷一遍（工程里被 git 跟踪的要 `--force`）。程序**不会**偷偷改这些文件（改别人的 git 工作树是惊吓，不是帮忙）；`AWM_NO_SKILL_HINT=1` 连收尾那行提示也关掉。
