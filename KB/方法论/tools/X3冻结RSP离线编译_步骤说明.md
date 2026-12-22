# X3 冻结源码与依赖的离线编译

用途：不用 Unity，把指定 Git tree 的 GameMainLogic 全部源码编到隔离目录；适合共享 Unity 被占用、主仓在途改动不能动的合并验收。首次成功案为 `第3包_20261030/df11整体合入dev_festival_20261104/offline_compile_receipt.json`：7398 源、exit0/errors0。

## 输入与边界

- `--repo` 为自己的稀疏 WT；`--ref` 是冻结的 commit/tree。
- `--template-rsp` 用已验证的 GameMainLogic 响应文件，只复用编译参数和引用，不复用其中的源文件清单。源码从 Git archive 获取；只提取 `.cs/.asmdef`，不会写 `.unity`。
- `--out` 必须在仓外，建议 D 盘。工具只写此目录，不连接 Unity、不写主仓工作区。
- 若任务禁止读取主仓，先澄清只读编译依赖的范围。编译时以 `--allow-reference-root` 明确允许根；只读复制 DLL 和指定的 UnityAdditionalFile.txt 到输出目录，按 SHA 记录。不得把“只读”扩大成导表、刷新或编译主仓。

## 执行

先准备（只读 Git 对象，不读主仓依赖）：

```powershell
python -X utf8 C:\ADHD_agent\KB\方法论\tools\x3_frozen_rsp_compile.py --repo <own-WT> --ref <commit> --template-rsp <known-good-GameMainLogic.rsp> --out D:\<isolated-build> --prepare-only
```

获得必要的依赖读取授权后，用同样参数去掉 `--prepare-only`，加：

```text
--reuse-prepared
--compiler "C:\Program Files\Unity\Hub\Editor\2022.3.61f1c1\Editor\Data\DotNetSdkRoslyn\csc.dll"
--allow-reference-root <逐个必要依赖根；可多次传入>
```

新 ref 用新输出目录，或重新准备；`--reuse-prepared` 会严格核对 tree 与每个源码 SHA，不接受错版缓存。GameMainLogic 范围排除其下其他 asmdef 与 `~` 目录，新增源码自动进入清单，避免 Unity 旧 csproj 漏编。

## 验证与接管

- `result.json` 必须同时为 exit_code=0、errors=[]，`compile.log` 不得有 CS8032/CS8034/CS8785 生成器加载失败。不能把“新增错误0”当“总错误0”。
- Roslyn 分析器 DLL 必须保留原 basename；哈希放父目录。改文件名会使生成器加载失败，进而冒出 HudTypes / mErrCodeIndexName 等缺成员，禁止因此修改业务源码。
- 保留编译器、349 等实际依赖数、每个源与引用 SHA、rsp SHA、日志 SHA。失败尝试单独保存，不能冒充当前结果。
- 如最终只又合入文案/资源，编译结果的适用范围用两次 `client/Assets/Scripts` Git 子树 SHA 完全相等证明；任意 C# 变化必须重新编译。
- 这只证明离线编译，不代替 Unity、运行逻辑、GUI 或录屏验收。发布时 DLC/整包适配另核。

## 目标源码升级框架时（2026-11-04）

若 GameMainLogic 缺 `WndMgr.DestroyCachedFullScreen` / `GameQuality.SimulatedMemoryMB` 等成员，先比冻结 DLL 与同树框架源码；不要修改业务代码去适配旧 DLL。最新合并树的实证链为 `FrameworkConfig`（8 源）→ `Framework`（606 源）→ `GameMainLogic`（7423 源），三者 exit0/errors0。

工具现在支持 `--assembly FrameworkConfig --source-root client/Assets/TFWConfig` 和 `--assembly Framework --source-root client/Assets/TFWCore/Script`。默认参数仍编 GameMainLogic。每层使用对应的原始 RSP 参数，引用和生成器复制后保持 basename；按同一 tree 冻结源码，编上层前将 RSP 中相应 `.ref.dll` 指向已重编的下层结果。`--reuse-prepared` 同时核 tree、source-root 和每个源码 SHA。

依赖模板优先用已有 D 盘快照；必须读取主仓编译依赖时仍遵守本单授权范围，只读 RSP/DLL/指定 AdditionalFile，不连接 Unity、不触发主仓编译、不写回主仓。失败日志先另存，再重跑。完整例证见 `KB/产出-数值设计/X3_11月黑五节日/第3包_20261030/df11整体合入dev_festival_20261104/refresh_627e_445c/offline_compile_receipt.json`。

## 协议和分支回合的补充门禁（2026-11-04 !5080）

GameMain 编译成功不能替代协议生成一致性。合并涉及 `.proto`、`msgid.def` 或生成协议 CS 时，额外运行本人 WT 的 `.githooks/check_proto_gen.py --ref <最终commit> --all`；必须看到完整生成器比较一致。该闸自身不可用时也可能 exit0并打印警告，不能仅看退出码。稀疏 WT 若缺 `server/Tools/ProtogenCli`，只定向展开该项目及 csproj 明确 link 的配置/ProtogenCore/Editor protobuf 源，再运行；不需要 Unity，不运行主仓生成器。!5080的最终7426源编译与完整协议校验均成功，证据入口 `df11整体合入dev_festival_20261104/refresh_82fa_ae67/`。

多次回合后，最后一个 `MERGE_HEAD` 可能是来源而不是 MR 目标。`pre_push_check.py --dry-run <双父验证commit或真实commit> <实际MR目标SHA>` 必须显式用真实目标；否则会把目标已有 ConstConfig 行误报成“中间插入”。先比目标与候选 blob，不能为消除误报重排现役行序。

补充只读工具 `x3_merge_semantic_intent_audit.py` 支持整张表在某侧不存在（Git路径不存在才视为空表），以及显式 `--union-cell gdconfig/tsv/ActvOnline__ActvOnline.tsv:<AO>:RechargePointPackWhitelist`。该参数逐格核对三方完整成员的有序去重并集，并将每格作为例外登记；不放宽其他字段。原始L2会将同一并集按两父各报一次“第三值”，保留raw日志并附成员证明，不改写为raw全绿。

## LoopScrollRect.Runtime 也要按目标树重编（2026-11-05 !5171）
目标树的 `client/Assets/TFWCore/Script/UIExtensions/LoopScrollRect/Runtime`（独立 asmdef，Framework 层不含）改过时，GameMainLogic 会报 `LoopScrollRect does not contain DestroyedItemsRemovedCallback`。加一层：`--assembly LoopScrollRect.Runtime --source-root client/Assets/TFWCore/Script/UIExtensions/LoopScrollRect/Runtime`，模板 `D:\X3DF11DevLoopScroll_20261104\LoopScrollRect.Runtime.rsp`（把其中 Framework/FrameworkConfig.ref.dll 指向本次重编结果），再把 GameMainLogic 模板里的 LoopScrollRect.Runtime.ref.dll 换成新产物。模板路径替换用 Python，别用 sed（Windows 反斜杠会被当反向引用）。
