---
name: feedback_phone_review_local_folder
description: 用户要「发钉钉我手机看/听」时：钉盘「我的文件」已满、机器人只能发文字，直接打包到桌面本地文件夹让用户自己拖进钉钉
metadata:
  node_type: memory
  type: feedback
  originSessionId: 67c73b01-d030-4f55-b3d0-91679656c406
  modified: 2026-11-10T07:48:15.066Z
---

用户说「发到钉钉，我手机听/看」时，别走 dws drive 上传（11-10 实测「我的文件」容量已满 insufficientCapacity），机器人 send-by-bot 只能发文字/Markdown，发不了音视频文件。

**Why:** 11-10 星璃声音审听，尝试钉盘上传失败后用户说「你弄到本地文件夹，我自己手动发」。

**How to apply:** 直接在 `C:\Users\linkang\Desktop\<主题>_手机\` 建文件夹：音频统一转 mp3（ffmpeg -b:a 160k），视频保留 mp4，文件名用「编号+中文说明」（如 `1台词A_旧冷声v3.mp3`）按审听顺序排，Start-Process 打开文件夹，回复里列清单和要用户回答的选择题。不删桌面上用户已有文件。相关：[[reference_x3_hero_skin_video_production]]
