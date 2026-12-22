---
name: feedback_recording_drafts_on_d
description: 录屏原始帧/中间mp4一律写D:\KB_录屏过程稿\<KB同路径>，KB里只落最终成片
metadata:
  type: feedback
---
录屏过程稿（原始帧、raw mp4、废片）一律写 `D:\KB_录屏过程稿\<与KB相同的相对路径>`；`C:\ADHD_agent\KB\` 里只放最终成片。

**Why:** 2026-10-13 万圣全活动录屏，原始帧直接写进 KB(C盘)，被杀的录制残留截帧 1.5h 写了 3.7G，C盘两次见底(0.74G / 40MB)，Unity 弹低磁盘模态框卡死桥。用户让人把录屏过程稿迁到 D 盘并定了这条规矩。

**How to apply:** 录屏脚本分两个目录常量：OUT=D盘过程稿（rec.start / rec.build 的产物）、FINAL=KB（rr.compose 的成片）。录制中断后先 `x3_game_rec.stop()`（见 [[reference_x3_kb_tools_catalog]]）。

- ☠ 2026-11-26：`D:/KB_录屏过程稿/产出-数值设计` 实际是指向 `E:/KB_录屏过程稿_fromD/` 的链接。E 盘满了（可写 0 字节）时，往这里写会报「磁盘空间不足 / No space left」，而 df 显示 D 盘还剩 13G，容易判断错。临时办法：写到 `D:/KB_录屏过程稿/_D盘直写/<同 KB 路径>`。排查方法：用 PowerShell `Get-Item <每一层> | select LinkType,Target` 逐层看哪一层是链接。

## 补充（2026-12-01 合并 3 份同主题 feedback）
- **KB 只放用户确认过的终版**，放在 `_FINAL_*` 子目录，README 写一行指向 D 盘过程稿位置；开工就把工作目录建在 D 盘对应路径，别先写进 KB 再搬。Why：万圣录屏验收 23 轮，过程稿堆在 KB 里攒到 4.1G/12626 个文件，有用的只有 3 条终版。(原 screen_recordings_on_d_drive)
- 不受此条约束：竞品素材、美术成品视频（互动视频/皮肤视频）不算录屏。先例：`KB\产出-数值设计\X3_8-10月节日需求\万圣录屏验收_20261011\` 过程稿已搬 D 盘。关联 [[reference_output_paths]] [[reference_x3_worktree_cleanup]]。(原 screen_recordings_on_d_drive)
- **C/D 分工**：worktree、编译、导表、Unity 工程一律留 C 盘；只有录屏/验收视频（x3_review_video.py 输出、review_*.mp4、抽帧）放 D 盘（如 `D:\x3_review\<案子>\`），交付给 D 盘路径。Why：10-13 我提议 worktree 建 D 盘被否——「D 盘还是不用的，还是得 C 盘做，只是录屏弄到 D 盘」。C 盘紧时先清自己的临时 worktree/构建产物（删前列清单确认）。相关 [[project_x3_alliance_mobilization]]。(原 disk_c_dev_d_recordings)
- **中间产物 3 天直接删，不用问**（用户 10-21：「视频出来了之后中间产物过了3天干掉就行」）：范围=`%TEMP%\claude\<项目>\<会话>\scratchpad\` 下录屏拆帧目录（同目录图片≥20 张，如 flowA~H / rec* / frames / review_out），按文件自身 mtime>3 天删，活跃会话里的旧帧也算。不删：mp4/webm/mov 成品、会话 scratchpad 根目录散放的图（混有原图/素材）、当前会话。首次执行删 5379 文件 7.05G（C 盘 4.8G→11.9G）。配套 [[reference_x3_worktree_cleanup]]。(原 recording_intermediates_3day_purge)

- 🔴(12-01 更新) D 盘已经长期在 0~3G 之间（12-01 被录屏写爆两次），**录屏原始帧和过程稿默认改写 E:\KB_录屏过程稿\<KB相对路径>**，不再写 D 盘。KB 里只放 MP4 成片和关键帧总览。D:\KB_录屏过程稿 下的旧目录逐步搬到 E 盘，原位置留目录链接。
