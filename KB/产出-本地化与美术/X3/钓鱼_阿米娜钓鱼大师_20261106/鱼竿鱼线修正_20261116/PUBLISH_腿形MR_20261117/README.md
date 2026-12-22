# 阿米娜腿形四段媒体 · df MR交付

用户关心：已认可的腿形四段真正进入df待审，保留原时序。

## 已提交与推送
- MR [5751](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5751)，opened/非Draft，未合并。
- 提交 `a7615031f77cac48d015408535d12d59fced2a35`；ls-remote与local一致，未推送提交数0；正常commit/push hooks通过，未跳检。
- 分支 `feature/fishing-amina-leg-fix-df-20261117`；WT `D:/X3Worktrees/fishing-amina-leg-fix-df-20261117`；开工最新df基线 `204434ae3efe9147969810363bc156bace1c8e45`。
- GitLab changes回读仅4个MP4，未改meta/DK/代码/配置/奖励时序。发布：**客户端DLC**。

## 实际发布候选四片SHA256

- FishingGame_AminaEnterReel20261113Video.mp4: `51b74a1d7f8a625cec1be64b993a2a262044a7d5f7a5e5594b96d611e8db652e`
- FishingGame_AminaSternReelLoopV7cVideo.mp4: `6a660784bab147e968eeacd76d3033598217419046c65f9fcb9c04afb398aadf`
- FishingGame_AminaCatchHold20261113Video.mp4: `f95d87f95b2a69eb05b81f873074353d1908ea82fea56021d3b6bd31099e33d8`
- FishingGame_AminaReturnIdle20261113Video.mp4: `836e2dac3f21b4f970a35f5b538541a2f219bb68f03abd57b468f564ea9df058`

## 码率裁定与验证
- 初始进入片CURRENT SHA16e19a62cd03e6da4ef914a7b0a0698d3724bee37137520d0bc46552d1e20096，6.519095Mbps，被6Mbps×1.05门禁拒绝。按leader11-17 14:44明确裁定，仅进入片压码到6.060546Mbps，SHA更新为上表；其他三片严格保留CURRENT原字节。历史阻塞记录blocked.json保留，现已解决，不是当前未提交状态。
- 进入片仍720×1280/24fps/61帧/2.541667秒；其余三片57/31/61帧、2.375/1.291667/2.541667秒。均H264/yuv420p/无音频、完整解码exit0。
- compression-review/compare-frame-0.png、compare-frame-30.png、compare-frame-60.png为开头/抬腿关键帧/结尾两侧720×1280原尺寸对照，另有1:1腿部裁切；均已目视未见明显压码画质劣化。review.json记录结论，不用误差数值代替目视。
- 原实机证据：C:\ADHD_agent\KB\产出-本地化与美术\X3\钓鱼_阿米娜钓鱼大师_20261106\鱼竿鱼线修正_20261116\CURRENT_腿形全链路修正_20261116/腿形全链路修正_实机.mp4（33.833秒，11-16真实手竿完整链路）；步骤、runtime-test.json同目录。11-17 leader14:39已转达用户认可。本次仅压码离线验，不冒称新增Unity实测。

## 已知瑕疵与共享现场
- 移动时存在二维交叠；进入/入水中段水花偏大；MR已明示，不宣称完美。
- 主仓4片仍是原CURRENT四SHA，已再算哈希确认，未自行还原；共享Unity未调用、未切分支。实际进入片发布候选压码版目前仅在本WT和远端分支。
- 首轮hook自动压码提交e39dcf0d4f3保存在仅本地local/fishing-amina-hook-transcode-20261117，不再当作交付commit；最终以a7615031f77及MR !5751为准。不删除历史或改写旧腿形归档。

## 接管与换皮
- 原生成/端点/规范方法仍读CURRENT目录和主README；四条路径与GUID沿用，不另注册DK。后续更换必须连同Enter/ReelLoop/CatchHold/Return四段相连端点核，不拿只换首帧作为解决。
- 精确SHA提交先禁用视频hook弹窗和自动转码（拒绝转码，不是跳过校验），提交后核LFS oid；若超门禁则先报告裁定，不擅改已认可视频。
- 下一步leader审查合并。此窗口不自合、不动共享原片。
