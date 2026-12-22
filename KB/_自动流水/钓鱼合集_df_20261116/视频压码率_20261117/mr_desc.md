## 钓鱼两段视频压码率（!5679 遗留）
!5679 里两段钓鱼视频的码率超过 6000kbps 上限，当时只能跳过视频检查提交。这次把它们重新压到上限以下。**只改这两个 mp4（LFS），.meta 和 guid 都不动。**

| 文件 | 原码率 | 新码率 | 大小 |
|---|---|---|---|
| FishingGame_AminaEnterReel20261113Video.mp4 | 7,487 kbps | 5,390 kbps | 2.38MB → 1.71MB |
| FishingGame_AminaReturnIdle20261113Video.mp4 | 6,685 kbps | 5,404 kbps | 2.13MB → 1.72MB |

码率是 ffprobe 读出的视频流 bit_rate。

### 编码
从仓内原片重新压（df 上的 LFS 对象）。

参数：libx264 High、yuv420p、两遍编码、目标 5500k、maxrate 6000k、bufsize 11000k、`-fps_mode passthrough`。色彩标记 bt709 / tv 与原片一致，原片的 metadata 也保留。

以下都和原片一致：
- 分辨率 720×1280
- 24fps
- 61 帧
- 时长 2.541667s
- 无音轨
- 无 alpha、不是 sbs
- 61 帧的 pts 逐帧相同

### 画质与接缝
- 逐帧对比原片：
  - EnterReel：PSNR 平均 45.3 dB（最低 43.1），SSIM 平均 0.989（最低 0.9865）。
  - ReturnIdle：PSNR 平均 46.7 dB（最低 45.2），SSIM 平均 0.992（最低 0.9891）。
- 首、中、尾三帧并排对比图见附件路径，肉眼看不出差别。
- 接缝。前后片段之间本来就有差异，PSNR 在 28~32 dB，来自源素材本身。重压后每个接缝的变化都在 0.3 dB 以内，没有引入新的跳变：
  - SternIdleV7 尾帧 → EnterReel 首帧：31.07 → 30.98 dB
  - EnterReel 尾帧 → ReelLoopV7c 首帧：28.43 → 28.21 dB
  - CatchHold 尾帧 → ReturnIdle 首帧：32.28 → 32.20 dB
  - ReturnIdle 尾帧 → SternIdleV7 首帧：30.72 → 30.42 dB

### 校验
- 在干净的 sparse worktree 中提交，`check_video_assets.py` 视频检查 exit 0，没有用 SKIP，也没有加 --no-verify。

### 未验证（需要 Unity）
- 还没在 Unity / 真机上播放验证。码率降低后帧结构不变，理论上不影响 RVideoPlayer 的 crossFade 和接缝。等共享 Unity 空出来后，从钓鱼主界面抛竿看 EnterReel，收杆看 ReturnIdle，各一次。

### 发布方式
- 客户端：只换了视频资源，按 DLC 下发（能否只发 DLC：未核）。
- 服务端：无改动。
- MESSAGE_VERSION：不涉及。
