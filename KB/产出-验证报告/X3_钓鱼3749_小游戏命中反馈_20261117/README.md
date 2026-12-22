# 钓鱼小游戏命中反馈：方案与离线预览

最新状态：11-17 15:33 leader 已批准本方案；命中反馈及移除三礼包已实现、离线全量编译0错、官方导表exit0，已推送 Draft MR !5756（66c5526c928）。**共享 Unity 实机待排期，未验收完成。** 生产状态与证据以 [IMPLEMENTATION.md](IMPLEMENTATION.md) 为准；下文保留已批准的方案和离线示意。

目标：玩家命中时，中间判定带短暂提亮，能立即感知操作成功。

## 建议效果

- 只使用当前 `success == true` 判定。当前没有普通命中／完美命中的额外档位，不新增分级。
- 中间判定带沿用当前资源颜色，0.06 秒提亮，随后 0.22 秒回落，总计 0.28 秒。现役判定带实际为绿色，下方金色弧条是收线进度；不改变任何判定范围。
- 只改亮度，不移动、缩放摆针，不震屏，不新增未命中反馈。保留原有声音、黄光、进度条反馈。
- 新命中先终止旧 tween、恢复基色，再重新播放；结束收线、关闭窗口、重新开始都清理。使用独立材质实例，避免污染共享材质；销毁窗口时释放。
- 不添加新图、特效 prefab、DK、文本或配置。

## 直接查看

- `命中反馈_离线示意.mp4`：720×1392、30fps、5.2 秒；上方明确标注离线示意。
- `命中反馈_离线示意.gif`：同一示意的缩小版本。
- `before.png` / `peak.png` / `restored.png`：原状、最亮、恢复三个时刻。
- `comparison_report.html`：生成这些预览的自包含页面；背景图已内嵌。页面默认展示原状，MP4/GIF 展示动画。

预览时间点：0.65 秒单次命中；2.4、3.2、4.0 秒连续命中。现有点击冷却为 `44/60 ≈ 0.733` 秒，因此连续示意间隔使用 0.8 秒，不把冷却内的点击伪装成有效命中。打断重播还需代码级检查和后续实机验证。

背景取自已有 `runtime-v3/q4-reel-ready.png`，用现有像素模拟局部亮度曲线；不是新功能实机视频，也不演示人物或摆针运动。最终客户端使用 Image 材质 `_Color` 动画，不使用截图选色。

## 现役链路与预计修改

分析基线：`origin/dev_festival`，SHA `204434ae3efe9147969810363bc156bace1c8e45`。完整文件指纹和 prefab 属性见 `inspection.json`。

1. `client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.cs`：`Hit()` 仅在成功分支加一个表现调用。判定公式不变：`Abs(DeltaAngle(0, pointer.z)) <= 50 * rod.HitAreaBp / 10000`。
2. `client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.Reeling.cs`：复用现役 `AnimateReelProgress()` 的材质实例 + DOTween 写法，新增中间判定带绑定、0.28 秒动画、重入和清理；初始化从原材质读取基色，结束恢复原值。

目标节点为 `SafeArea/Content2/Progress/FishingProgress/Progressbg/fill1`。同层 `fill2` / `fill3` 根据鱼竿 `HitAreaBp` 覆盖两侧；不调整它们的填充比例，也不改变 `lINE` / `lINE2` 两根分界线。

资源依据：

| 用途 | 当前资源 / 属性 |
| --- | --- |
| 判定带材质 | `client/Assets/Res/UI/Materials/FishingReelSuccessZone.mat`，GUID `a8dbefeda5e6b614f9017070c7d2b41a`，原 `_Color=(0.38,1.25,0.42,1)` |
| 判定带贴图 | `client/Assets/Res/UI/Spirits/FishingReelingX320261020/Fillbg.png`，GUID `00d973653ef36ab43af4bf1678eba264` |
| 支持亮度动画的 shader | `client/Assets/Res/Shader/UI/UIImageNormal.shader`，GUID `d4be383eaccc479c9405cbe6e6f217ae`；顶点颜色乘 `_Color` |
| 原有成功反馈 | `AnimateReelProgress()` 已有 0.24 秒进度插值和 0.30 秒亮度回落；这次补判定带的局部响应 |

## 后续验收与边界

leader 认可此方案后，再在最新 df 独立 WT 实现，离线编译 0 错；共享 Unity 排期后只验命中、连续命中，并验证结束／关闭后无残留。发布方式为客户端 DLC。

此次只交方案与离线示意，未占用共享 Unity；不将视频可解码或静态截图称为客户端验收通过。

生成脚本：`E:\X3FishingHitFeedback_20261117\build_preview.py`。媒体解码、帧数和静态恢复检查见 `preview-verification.json`。
