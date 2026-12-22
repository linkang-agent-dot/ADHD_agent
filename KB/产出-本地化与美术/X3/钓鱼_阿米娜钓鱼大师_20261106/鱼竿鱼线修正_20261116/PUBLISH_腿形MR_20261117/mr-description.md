阿米娜从进入收线、循环到收获停留、返回时存在腿形穿帮，本MR替换已获用户认可的四段相连视频。保持现役时长和帧数，仅进入片按11-17 14:44裁定压码以通过仓库视频门禁。

### 媒体与SHA256

- `client/Assets/Res/Video/VideoRes/FishingGame/FishingGame_AminaEnterReel20261113Video.mp4`
  - SHA256 `51b74a1d7f8a625cec1be64b993a2a262044a7d5f7a5e5594b96d611e8db652e`；61帧，2.541667秒。
- `client/Assets/Res/Video/VideoRes/FishingGame/FishingGame_AminaSternReelLoopV7cVideo.mp4`
  - SHA256 `6a660784bab147e968eeacd76d3033598217419046c65f9fcb9c04afb398aadf`；57帧，2.375000秒。
- `client/Assets/Res/Video/VideoRes/FishingGame/FishingGame_AminaCatchHold20261113Video.mp4`
  - SHA256 `f95d87f95b2a69eb05b81f873074353d1908ea82fea56021d3b6bd31099e33d8`；31帧，1.291667秒。
- `client/Assets/Res/Video/VideoRes/FishingGame/FishingGame_AminaReturnIdle20261113Video.mp4`
  - SHA256 `836e2dac3f21b4f970a35f5b538541a2f219bb68f03abd57b468f564ea9df058`；61帧，2.541667秒。

进入片：原CURRENT SHA16e19a62cd03e6da4ef914a7b0a0698d3724bee37137520d0bc46552d1e20096，6.519095Mbps；仅压码后SHA51b74a1d7f8a625cec1be64b993a2a262044a7d5f7a5e5594b96d611e8db652e，6.060546Mbps，仍720×1280、24fps、61帧、2.541667秒。其余三片与CURRENT原字节一致。
.meta、DK、代码、配置与CatchHold的26/24秒飞入标记不变；净差仅四个MP4。

### 验证与证据
- 四片完整解码exit0，均720×1280/24fps/H264/yuv420p/无音频。正常commit/push hooks通过，未使用--no-verify或跳检；远端SHA与提交a7615031f77cac48d015408535d12d59fced2a35一致。
- 11-16真实手竿全流程实机（33.833秒；原生开始→收线→收获/停留→返回）：C:/ADHD_agent/KB/产出-本地化与美术/X3/钓鱼_阿米娜钓鱼大师_20261106/鱼竿鱼线修正_20261116/CURRENT_腿形全链路修正_20261116/腿形全链路修正_实机.mp4；步骤/运行证据同目录腿形全链路修正_实机_steps.json、runtime-test.json。11-17用户看完认可短杆/腿形，leader14:39通知照常提MR。
- 进入片压码对比：C:/ADHD_agent/KB/产出-本地化与美术/X3/钓鱼_阿米娜钓鱼大师_20261106/鱼竿鱼线修正_20261116/PUBLISH_腿形MR_20261117/compression-review/compare-frame-{0,30,60}.png；每侧原尺寸720×1280，另有关键帧1:1腿部裁切。开头/抬腿关键帧/结尾已目视，未见明显画质劣化。仅编码转换，不重出动作或改配时。
- 本次未占共享Unity；压码版只做离线解码/三帧对照，不冒称新Unity实机。共享主仓仍保留原四片叠加，已报告leader，未自行还原。

### 已知瑕疵
- 移动时仍有二维交叠。
- 进入/入水中段水花偏大。
- 本MR保留已认可版本，不宣称所有视觉细节完美。

### 发布方式
**客户端DLC**。无服务端、协议、代码或配置改动；不自合，由leader审查后合。