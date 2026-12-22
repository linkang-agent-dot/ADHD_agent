# 线出水实体钩：候选04，两段×两档

按leader16:35最新裁定：钩件放大24px／36px，CatchHold悬空阶段和ReturnIdle前段持续挂在原线头，允许接头帧只增加钩子。**尚未替换Unity、未整合四段、未提交媒体MR。**

## 先看两条原片同步对比

- [24px：收获接返回](收获接返回_原片vs24px.mp4)
- [36px：收获接返回](收获接返回_原片vs36px.mp4)
- [收获末帧：原片／24px／36px，三侧均720×1280原尺寸](CatchHold_f30_原片_24px_36px_原尺寸.png)
- [返回f6：原片／24px／36px，原尺寸](ReturnIdle_f06_原片_24px_36px_原尺寸.png)

拼接对比仅将两段顺序连接，保留各自帧数和24fps，未冻结、变速或插帧；完整92帧／3.833秒。两个片段各自的候选、原片并排视频、原尺寸关键帧在四个CatchHold／ReturnIdle子目录。它们是媒体离线对比，不能冒充Unity实机录像。

## 本轮修改

- 继续使用现役FishingBait.png下方RGBA弯钩；保持原配色，长边24px（24×21）和36px（36×31），不再按小游戏UI投影尺寸缩成11px。建议优先看36px，可读性更稳；24px供较收敛的对照。
- 两段均逐帧跟随原线头位置，小幅摆动；ReturnIdle f0～24持续可见，靠近水面后由既有水面遮住钩体。没有旧候选f6就入水、悬空线头重新变空的情况。
- CatchHold f30与ReturnIdle f0的钩层位置505,146、角度0、尺寸和RGBA层SHA完全一致；接头不会通过淡入淡出把钩藏掉。源片人物姿态和场景仍是原片，未为对齐钩子改人物、竿或场景。
- 浮漂在返回到水面后（f26起）恢复旧版同帧的橙色浮漂，原片本已有漂时退出补件；悬空阶段专注可见钩，不在接头另添浮漂，遵守“接头只加钩”。
- 所有合成母版只在附件区域改变像素，区域外逐帧完全等于已认可腿形源片。H264重压会有正常全帧压缩差异，不把最终MP4像素说成逐字节不变。

## 验证

四条候选和四条逐帧对比都保留原分辨率／帧率／帧数：CatchHold720×1280、31帧、1.291667秒；ReturnIdle720×1280、61帧、2.541667秒；并排视频1440×1344（含64px标题栏），每侧画面原尺寸。全部完整解码exit0、H264/yuv420p/无音频、实际视频码率低于6Mbps。两条拼接对比同样decode0且92帧。

| 片段 | 档位 | 类型 | 视频码率 | 帧数 |
|---|---|---|---|---|
| CatchHold | 24px | candidate | 5.056Mbps | 31 |
| CatchHold | 24px | comparison | 5.228Mbps | 31 |
| CatchHold | 36px | candidate | 5.054Mbps | 31 |
| CatchHold | 36px | comparison | 5.186Mbps | 31 |
| ReturnIdle | 24px | candidate | 4.317Mbps | 61 |
| ReturnIdle | 24px | comparison | 4.220Mbps | 61 |
| ReturnIdle | 36px | candidate | 4.318Mbps | 61 |
| ReturnIdle | 36px | comparison | 4.349Mbps | 61 |
| 收获接返回 | 24px | joined comparison | 4.560Mbps | 92 |
| 收获接返回 | 36px | joined comparison | 4.631Mbps | 92 |

原尺寸自看过收获末帧两档、返回f6/f18/f24/f26，另逐帧检查悬空段，钩持续跟随线尾、接头有钩、入水时才遮挡。原片水花、云海及人物动作保留；这些不是本轮修复项。尚待leader／用户确认钩件尺寸和效果，通过后再整合四段、独立MR和Unity全流程验收。

## 接管与状态

源码及逐帧母版：D:/X3Media/FishingHookFloat_20261117/make_hook_candidates04.py、candidate04_two_sizes；交付脚本deliver_candidates04.py。verification.json列出全部媒体SHA、逐帧附件位置／角度／可见像素、接头层SHA与源片SHA。本轮无AI后端生成调用，无共享主仓／DK／meta改动。

历史候选02的11px且f6后无钩、候选03的11px版本已被本轮替代，仅保留排障历史，不可取作发包文件。当前唯一审看入口为本候选04目录；未获最终定稿，不改CURRENT目录。
