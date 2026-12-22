# AWM 竞品真机取证

目标：用原包补充“游戏里实际显示什么”的证据，明确登录、新手引导与节日入口的边界。安装成功或取回图片本身不能证明进入游戏、活动在线或限定内容可购。

## 当前可复用案例

[2026-11-17 Last Asylum 最小用例](20261117_LastAsylum_最小用例/README.md)：四split原包安装、启动、取图通过；关闭可选Google登录后显示游戏启动图，但报`Cannot resolve destination host`，游客与活动仍未核。[Last War启动检查](20261117_LastWar_启动检查/README.md)：三split安装后到“開始遊戲”页，未进入游戏。AWM任务结束自动卸载新装应用、释放手机，不能假定下次仍保留进度。

已目视检查且任务正常结束后，可用`scripts/awm_review_startup.py`保存过滤后的任务/输入verify/释放证据，并填写已begin的GUI取证记录；参数见脚本argparse。该脚本只接受人工已看的启动边界，不自动判定游戏或节日通过。

## 操作顺序

1. 先读[AWM接入手册](../../方法论/活动程序开发/X3云Unity接入_20261117.md)和当前官方AWM skill；查 CLI `whoami --json` 的真实权限，旧viewer记忆不能覆盖实际developer权限。不读/复制AWM本地凭据。
2. `awm devices --json`，从ready安卓选机，跳过busy。**11-19用户新口径覆盖原“每次只跑一台”**：按整体占用率自行增减，低占用时可多用，忙时收缩；11:30–13:30、18:00–19:30、21:00后优先，深夜空闲可充分并行，不设固定一台上限，不用takeover。平台任务原子租约避免同一任务内设备冲突；本地借用登记不是全局调度锁，逐步job之间仍须核设备是否被其他任务租走。**ready只代表空闲，不保证时间/联网正常。** 本轮[设备对照](设备环境_20261117.md)发现SM-T860时钟在2023且DNS失败，SM-G9910时间/DNS正常；联网报错先一次只读诊断，不盲目重装、不改共享设置。原访客进度仅在原机时，不为并行接管未知账号。
3. 按gamelab实际目录响应定位版本。单个base.apk可能缺ABI/资源split；读AndroidManifest和包README，使用同一版完整原签名split。`scripts/awm_prepare_apks.py`支持按已取目录清单下载、核对来源manifest，并生成固定LF校验清单；Key只经现有gamelab读取工具环境使用。
4. 输入与APK放D盘独立目录，`awm run --no-git --dir <该目录> --device serial:<空闲设备> --output 'out/**'`。不要同步用户主目录、项目仓或凭据。手机任务不加等环境的`--wait/--queue-timeout`。
5. 远端只用 `$AWM_ADB -s $ANDROID_SERIAL`，先查目标包是否已存在，已存在就退出，不覆盖/打开前人的竞品账号。四split用`install-multiple`；准确resolve launcher再`am start -W`，保存PNG原图和版本。
6. 交互先读新鲜原生UI树，优先exact resource-id。允许按唯一、clickable、enabled节点的当前bounds生成点按；不能从截图猜点。Unity若只暴露整块Surface，不把原生节点当游戏内部按钮。没有可用绑定则记缺口。
7. 不填账号、不建/选Google身份、不购买。可关闭可选登录检查是否有游客入口；若强制登录且无游客就跳过。未知设备上不先截图第三方登录面板：先在内存查原生树，取消后仅取游戏前台且无原生密码/邮箱字段的画面，输出只保留脱敏控件字段。SDK若无法安全关闭就记边界，不保存账号面板或logcat。录屏单段≤30分钟，结束立即stop/get。
8. fetch后目视实际画面，区分系统登录、资源更新、游戏引导、活动入口。`awm verify`核对提交输入；查任务清理日志及设备ready/无job，及时释放。单次启动默认卸载；跨轮热更/引导可按下述严格归属方式临时保留，最终清理另验，不在每次重装中丢进度。

## 接管时要知道的限制

- Windows产生的shell/校验清单固定用二进制LF写入。CRLF会让macOS shasum把`\r`算入文件名，在装包前失败。
- AWM没有可用的云端Unity编辑器，真机授权不扩展为修改共享Unity、项目代码或beta后端。
- 手机时钟可能不准；研究日期以协调器任务时间为准，截图状态栏日期不作活动日期证据。
- 包版本与静态拆表同号，也不能证明线上热更表完全相同。需要实际活动画面和原配置分别引用。

## worker重启/lost的恢复经验

`lost`只说明平台失去执行状态；不能推出应用未安装或已经清理。WOS本次原任务lost后，原脚本仍曾自行结束，设备显示ready，但应用清理没有平台成功日志。先恢复自己工作区的`out/`，保留原lost状态；只读收集任务通过不等于原手机任务通过。

本轮已验证：以原始未变输入/同一workspace重入，只执行`test -d out`并收集`out/**`，日志须为0写入/0删除，整个收集任务**不带device**。CLI另有`--no-sync`可直接使用现有工作区；`--no-source`是空临时目录模式，不能与workspace组合。复用前先读当前`awm run --help`，不要把两个模式混用。

恢复手机只借重新确认空闲的原设备：先核原任务的“安装前不存在+安装Success”，再核包版本、firstInstallTime和lastUpdateTime仍在原安装窗口。只在归属成立时继续或清理本轮应用，变化则退出；不能泛化成覆盖/删除前人应用。WOS恢复脚本还检查进程祖先链，变化即停止ADB；这不替代平台租约保证，worker异常仍须单独回报。来源与实际0次权限点击见[完整恢复链](20261117_WOS_S21对照/README.md)。

可复用工具：`awm_prepare_observation.py`从已验证集合建立新观察输入，保留旧输入以供verify；`awm_review_startup.py`在目视后归档任务、截图和释放证据。正常任务使用自动卸载日志；lost恢复只在严格归属与限定卸载JSON均满足时接受清理证据，不把ready当已卸载。

## 后续实证与接管要点

- **同输入复用可零上传**：Last Z重跑原目录/同workspace，fingerprint保持一致，0 hashed、0 objects、0 B；APK无需再下载/复制。仍须先查手机空闲再租，不能因为原来用过就直接控制。原输入不修改，后续动作单独留痕。
- **正常系统按键与游戏按钮分开**：本次已验证`awm device key <serial> back`可在自有运行任务下执行，无需takeover。Last Z的一次Back实际弹退出确认；没有据此声称X关闭成功。前后图片、当前包/租约和请求次数见[案例](20261117_LastZ_返回键验证/README.md)。
- **取消如实保留**：看到明确边界后可cancel及时释放。平台实际`cancelled / exitCode=-1`不改写passed；输入verify真与卸载成功分别核。`awm_review_startup.py`用`--observed-cancel-reason`加已看的实时原图/脱敏native元数据归档，不必取可能含诊断日志的取消输出包。
- **XAPK保留原件再解APK**：`awm_extract_xapk.py`复用Last War配方，只解manifest声明的分包、检查路径/CRC、写LF清单，解前须留512MiB余量；`inspect_apk_manifest.py`再核每包真实AXML的package/versionCode。来源APKPure必须注明，不称独立验签。P&S已跑通该链。
- **低空间时直接取原始分包**：`gamelab_xapk_ranges.py --inventory <实际目录JSON> --name <实际XAPK名> --out <D盘新目录>`；可先加`--inspect-only`确认服务器Range、分包与余量且不写文件。凭据仅进程内存，串行HTTP206逐段读取，固定ETag/Content-Range/长度，用ZipFile校CRC并按落盘字节算SHA；完整APK保留签名内容，另核各包AXML。该法从一开始就不保存外层XAPK，不能说“保留了整个XAPK”；不涉及删除已有文件。Top Force已实际取出912,296,399字节，125.518秒/231次Range，三个AXML同为3.5.1(100002)。解前512MiB、写入中256MiB应急余量不足即停，残片留存，不自动清理。协议实现依据[Python ZipFile](https://docs.python.org/3/library/zipfile.html)及[HTTPSConnection](https://docs.python.org/3/library/http.client.html)，APIURL仍必须来自已观察目录。
- **磁盘临界时不删原件抢空间**：停止新包和大文件，现有APK仍可只读复用。少量安全PNG可直接落`KB/竞品节日限定知识库/真机验证/<任务>/`；capture helper仅新增这个窄目录许可，租约/前台/账号敏感字段筛查仍保留。原始包继续留D。不能让下载/解包写满系统盘，也不擅自清理别的任务缓存。
- **资源版号与文件身份分开**：Last Asylum同名MD_GuideBigDialogue的原APK bundle与gamelab导出bundle字节不同；要并列保留来源，逐项核实际目标绑定/布局，不因同名就称同一热更文件。NGUI缩放的通用说明可参考[官方UIRoot文档](https://tasharen.com/ngui/docs/class_u_i_root.html)，项目运行值仍以原包/实机为准。
- **保留应用仅用于本次自有安装续测**：原安装须有“安装前不存在＋Success＋版本＋firstInstallTime/lastUpdateTime＋时区”证据，`awm_install_identity.py`只记录这些公开包字段。用手册的`--device-keep-apps`保留缓存，每轮仍停止游戏/释放设备；下轮启动前核同版、精确相同安装时间/时区及原安装窗口，变化即停。续测末尾再核归属后限定卸载并验证pm路径为空。现有WOS恢复清理配方已验证；LA[分步案例](20261118_LastAsylum_缓存续测/README.md)正在执行，最终清理未齐前不称完成。原来别人的预装包仍直接跳过，不借此放宽。
