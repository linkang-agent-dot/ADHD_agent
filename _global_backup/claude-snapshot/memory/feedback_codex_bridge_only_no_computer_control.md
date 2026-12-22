---
name: feedback_codex_bridge_only_no_computer_control
description: Codex窗口禁止控制电脑(鼠标/键盘/前台/坐标/computer-use),Unity游戏操作和录屏一律走bridge
metadata:
  type: feedback
---
Codex 窗口不许控制电脑：不动鼠标、不按键盘、不切前台窗口、不按屏幕坐标操作、不用 computer-use 或 UI 自动化。Unity 和游戏里的操作一律走 bridge / execute_code（反射调用 onClick、GM、读状态），录屏用 bridge 抓 Game 视图帧再合成 MP4。

**Why:** 2026-11-03 用户：「让codex不要控制电脑，都走 bridge」。用户自己在用这台电脑，Codex 抢鼠标键盘会打断用户。另外按坐标操作本来就是 GUI SOP 禁止的「截图试坐标」。

**How to apply:** leader 每条派活指令都写上这条；bridge 做不到的事让窗口停下来报 leader，不许退回用鼠标键盘。相关：[[feedback_no_second_unity]] [[project_codex_dispatch_leader]]

补：leader 自己也不许提「请用户点 Unity 窗口、切前台」这种办法（11-03 被用户说「别瞎搞」）。bridge 超时就放宽超时重试，或者查 Editor.log。
