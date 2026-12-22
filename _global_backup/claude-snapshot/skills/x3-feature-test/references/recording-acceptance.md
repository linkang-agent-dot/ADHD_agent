# X3 运行验收录屏

适用：X3 功能端到端验收、交互过程和 BUG 复现交付。纯静态查值、编译或导表检查按自身证据汇报，不为了出视频伪造运行过程。用户另有格式要求时按用户要求。

## 固定交付格式

- **左侧真实连续游戏录屏，右侧解释面板**：标题、当前步骤、操作说明、【通过／BUG／待优化】、事件时间线；需要强调局部时补黄框特写。
- **一个主题一条 MP4**，保留操作前提、触发、反馈和结果之间的连续关系。截图、burst 连拍及截图拼片均不能充当流程录屏。
- 本机现役组合是 `x3_game_rec.py` + `x3_review_rec.py`。合成器当前输出 H.264 / yuv420p / 30fps，画布 2000×1740；以脚本实际常量和 ffprobe 为准。源录制目标 30fps，源片实际帧率由采集时间戳核算，不能用输出补成 30fps 冒充采集流畅。 2026-10-30 已修正两个工具继承全范围 JPEG/PNG 导致 yuvj420p 的问题：显式转换为 TV range 并约束编码器 yuv420p；交付仍须实际 ffprobe，不凭命令参数认定格式。
- 交付同时包含 `_steps.json`、测试角色/服/活动实例、代码配置版本、日志/到账证据与对应视频时间点；只给视频不能证明奖品真实入账或重登持久化。

## 工具定位与调用

本机已验证的工具目录：`C:\ADHD_agent\KB\方法论\tools\`。换机器先按文件名定位，并读当前脚本函数签名，不照抄失效路径或猜参数。

| 工具 | 当前接口与作用 |
|---|---|
| `x3_game_rec.py` | `start(out_dir, fps=30, width=540)` → 业务操作 → `stop()` → `build(out_dir, raw_mp4, fps=30)`；采集 GameView RenderTexture 的连续帧 |
| `x3_review_rec.py` | `Marker()` 紧跟录制启动；每步 `mark(state, note, verdict, issue)`；`compose(raw_mp4, steps, out_mp4, title, rules)` 合成左右画面并保存步骤 JSON |
| `x3_review_video.py` | 仅复用解释面板绘制 `render`；不要走其「每步一张截图」的拼片流程替代真录屏 |
| `unity_focus.ps1` | 录前切 Unity 前台，避免失焦节流；不反射修改 GameView 的缩放或 maximized |

先读 `x3_game_rec.py` 的桥依赖 `x3_actv_shot.py` → `unity_bridge.py`。当前该录制器使用 CoplayDev Unity MCP bridge，不能因 DebugUtils 的 HTTP 21891 可达就假定录制器也可用；须实际核对 bridge 的工程与 Play 状态。多 Editor 时先明确目标，不让自动探端口录到别的工程。

参考代码骨架（业务操作由本次功能的真实入口驱动）：

```python
import sys
from pathlib import Path

tools_dir = Path(r"C:\ADHD_agent\KB\方法论\tools")
sys.path.insert(0, str(tools_dir))
import x3_game_rec as rec
import x3_review_rec as rr

# raw_dir 每次用全新的目录：start() 会删除该目录既有 f_*.jpg。
try:
    result = rec.start(str(raw_dir), fps=30, width=540)
    if "rec started" not in str(result):
        raise RuntimeError(f"录制未确认启动: {result}")
    marker = rr.Marker()
    marker.mark("进入活动", "从游戏真实入口进入", verdict="warn", issue="待验证")
    # 执行真实操作；每步读取业务结果后填写 verdict，不把默认 ok 当验证。
finally:
    rec.stop()  # start 调用超时也可能已挂上回调，因此仍须尝试停录。

rec.build(str(raw_dir), str(raw_mp4), fps=30)
rr.compose(str(raw_mp4), marker.steps, str(out_mp4), title=title, rules=rules)
```

## 录制与验收顺序

1. **确认被测版本生效**：服务端/客户端配置、代码和资源对应本次改动；读运行时值核对。确认测试角色已登录、活动实例已开且可走真实入口。共享 Unity 的当前使用者未交接前，不重编译、不切 Play。
2. **先列能在视频中看见的断言**：操作前状态 → 操作 → 期望反馈 → 实际结果。奖励/排行覆盖差一点达标、刚达标、首次领取、重复领取、名次更新与重登持久化；有结算则另验邮件。
3. **开录后再操作**：每步打点对应实际开始时间；GM 只用于准备资源/前置状态，不能直接改客户端积分/领奖缓存后宣称完整链路通过。`mark()` 默认是 `ok`，未核实步骤必须显式标 `warn` 并说明未核项。
4. **停录必须走 finally**：录制是 Unity `EditorApplication.update` 回调，Python 退出不代表回调自动停止。中断后先调用同工具 `stop()`，确认帧目录文件数/最后写入时间不再变化。不把旧帧混到重录里，也不未经用户确认删除过程稿。
5. **成片先自验**：ffprobe 检查编码、宽高、帧率、时长；ffmpeg 解码到 null 检查损坏；复看开头/关键操作/结尾，确认不是黑屏、停帧、倒置、拉伸、错误角色或错误活动。逐步对齐右侧说明与实际画面；服务端日志/到账记录与同次操作和时间对应。发现失败保留并标 BUG，不把标注写成通过。
6. **归档交付**：原始帧与源录屏按项目过程稿目录保留，最终 MP4、步骤 JSON、日志与验收结论归档到案子的验收目录并挂入唯一入口。报告明确哪些通过、哪些失败、哪些未测。

工具实现核对：2026-10-30 读取上述三个 Python 的现行接口与合成参数；该日期只代表文档与接口核对，不代表任何业务功能已完成录屏验收。
