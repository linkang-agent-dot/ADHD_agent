---
name: screen-black-band-diagnosis
description: 主屏黑带(10-10)与左屏点击没反应/白块(10-19)的排查判法、工具、修复顺序
metadata:
  node_type: memory
  type: reference
  originSessionId: 4decebb4-d1d1-4466-97b2-d9aa76dac00f
  modified: 2026-10-19T08:51:16.861Z
---

2026-10-10 主屏(XMI27A1 4K@175%)顶部约157-186物理行全宽黑带，压在所有窗口之上，GDI截屏也是黑。

**已排除（都没用）**：重启explorer / 模拟Win+Ctrl+Shift+B / ChangeDisplaySettingsEx CDS_RESET重设同分辨率 / 杀dwm(非管理员→拒绝访问)。
**判据**：EnumWindows(含cloaked、SetProcessDPIAware) 在黑带内无任何可见窗口，WindowFromPoint 命中 Progman ⇒ 不是窗口遮挡，是合成/驱动层。
**嫌疑（未验证）**：MuMuNxMain、GameViewer（都自带虚拟显示适配器，10-08起常驻）；另有OrayIdd虚拟显卡。
**待试顺序**：实体键盘Win+Ctrl+Shift+B → 退出MuMu看是否消失 → 注销/重启。先问用户是肉眼可见还是仅截图可见。

**用户判断（10-10）**：估计是某个 Claude 窗口（会话/操控屏幕的进程）动到的；用户决定暂缓，等手头事忙完再处理。下次可顺带查当时在跑的 Claude/Codex 会话是否做过屏幕/窗口操作。

**How to apply:** 下次再遇到同症状，跳过上面已排除项，直接从「退出MuMu」开始；若查明原因回写本文件。

## 「某块屏点击没反应 / 出现白块黑块」接手卡（2026-10-19 结论版）
工具：`C:\ADHD_agent\KB\方法论\tools\win_screen_probe.ps1`（list / hit x,y / clicks N），坐标一律物理像素。
屏幕：DISPLAY1=小米 4K 主屏在左(0,0 3840×2160，缩放 175%)；DISPLAY2=Dell 在右(3840,535，100%)。

**判法（按顺序）**
1. 先确认用户说的「窗口」是哪个程序：`list` 看标题 + 看截图。☠用户说「XX窗口」可能是 Windows Terminal 里 Claude 标签页的名字（10-19 我误当成 MuMu 游戏，白查一段）。
2. 白块/挡板：对白块里的点跑 `hit`，看命中谁。☠别按矩形尺寸去匹配窗口（最大化窗口实际范围和看到的白块对不上）。
3. 点击丢没丢：`clicks 25` 让用户点。收到了 = 系统层没问题，是某个程序自己不处理；用户点很多下却只收到几下 = 点击在半路丢了（查虚拟显卡）。
4. 程序本身：hung=False、`wt.exe -w 0 focus-tab -t <序号>` 能切 = 终端没卡。

**10-19 实例结论**
- 终端在左屏点标签页不切换，挪到右屏立刻好（用户确认右屏正常）。
- 期间左屏出现大白块，真身=用户打开的 Windows「设置」窗口最大化后没画出来，点击全被它吃掉；设置退出后，左屏命中恢复正常。
- ★关掉设置后仍残留白块（点击会穿过去，落到桌面或终端）⇒ 白块=**后台进程隐藏的控制台窗口(ConsoleWindowClass, 窗口隐藏)被画出来了**：第一块与 UnityShaderCompiler(153680) 的隐藏控制台窗口坐标完全吻合 (220,220)-(1942,1097)；当时 Unity 编辑器「未响应」。判法=工具 `consoles` 列出所有控制台窗口，拿白块左上角坐标去对（默认位置每个错开 44px）。Win+Ctrl+Shift+B、重启 ApplicationFrameHost 都清不掉；待验证解法=重启卡死的 Unity（会断别的会话的 Unity 工作，先问用户）。
- 白块（控制台窗口）后来看不见了，但用户说那块区域「仍然挡住点击」；`clicks 20` 只收到 1 次点击，点在 WT 标签栏 (2087,634)，WT 随后被激活到前台。待用户确认点了几下：点很多下只收到 1 下 = 点击在最底层就丢了，查罗技 Options+、GameViewer 等会拦截鼠标的软件；只点了 1 下 = WT 收到点击却不切换标签页。
- 根因未最终确认（主屏缩放/画面合成状态乱 vs 设置窗口挡住），嫌疑仍是 MuMu/GameViewer/Oray 虚拟显卡。

**修复顺序**：关掉挡住的空白窗口 → 实体键盘 Win+Ctrl+Shift+B（重置显卡驱动，脚本模拟无效）→ 主屏缩放 175→150→175 → 注销重登（终端会话之后用 `claude --resume` 接回）。

**☠排查脚本坑**：PowerShell 用脚本块当 EnumWindows 回调，输出会被吞掉 ⇒ 误判「没有窗口」（10-19 前半段「没有透明置顶窗口」的结论因此作废）。用上面的工具，或在 C# 里把结果收进 List。
