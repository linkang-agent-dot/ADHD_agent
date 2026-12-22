---
name: x3-feval-device-probe
description: X3 真机/Mac iOS 包 feval(9999) 直连读运行时状态的用法与表达式限制（无 lambda/强转/字符串下标，中文输出 GBK 乱码的绕法）
metadata:
  type: reference
---

- 游戏调试面板上的 `IP:` 就是设备本机 IP。Dev 包（手机、Mac 上跑的 iOS 包都算）会开 **9999 端口 = feval**，Mac 另外还开着 34999；SSH 22 要机主账号，别去猜密码。
- 命令（从 client 目录跑）：`python ../.claude/skills/DebugUtils/scripts/feval_runtime_debug.py run --endpoint <ip>:9999 --cwd C:/x3-project/client --no-console-fallback --skip-lint --timeout 30 --command "<表达式>" ...`，结果从 JSON 的 `output_lines` 里取。
- 表达式限制（2026-09-24 实测）：不支持 lambda；不支持 `(int)x` 这种强转写法（报 Syntax Error）；不支持 `string[i]` 下标（报 `get_Item not found`）；泛型 `WndMgr.Get<T>()` 能用，但返回 null 时不容易判断。
- ☠ 中文输出是 GBK 乱码 ⇒ 包一层 `System.Convert.ToBase64String(System.Text.Encoding.UTF8.GetBytes(<串>))` 拿回来本地解码；判断「文本进没进包」用 `TFW.Localization.LocalizationMgr.Get("<key>")` 加 `.CurrentLanguage`。
- UI 节点运行时的名字带状态后缀（如 `UIActvLogin [state: Shown_HasFocus, layer: Window]`），`GameObject.Find("UIActvLogin(Clone)")` 找不到；按唯一的子节点名 Find，前提是那个界面此刻开着。
- **为什么能直接连**（`GameBootLogic/Install/GameBoot/GameBoot.cs`）：`InitDebugInfo()` → `InitFeval()` → `EvaluationService.Run(9999)`，**无认证**。两条开启路径：①`AppInfos.IsDebug` 的包；②非 debug 包启动时请求内网地址 `dev.akacm.com`，能访问 ⇒ `EnableInternalDebugTools()` 打开全部调试工具（连续失败 3 次后不再尝试）。所以内网里的任何包都能被同网段的人执行任意 C#。改的只是运行时内存，重开界面/重启就还原。
- 🔴 待确认（09-24 已提给用户）：正式包能否连到内网 / `dev.akacm.com` 外网是否可达 ⇒ 决定正式包会不会暴露 feval。

[[project_x3_hero_handbook]] [[reference_x3_unity_bridge_direct]]
- 10-20 补测：`string.Join(",", <HashSet>)` 报 `Method 'Join(String, HashSet`1)' not found`；`new System.Collections.Generic.List<long>(...)` 报 `Failed to find generic method: List` ⇒ 集合只能取 `.Count`，要拿实例 id 得另找非泛型路径。看客户端启动多久用 `UnityEngine.Time.realtimeSinceStartup`（用来判断登录时间早于还是晚于热更）。
