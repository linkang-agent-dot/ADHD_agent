# video_avatar照片音频实际路由有4秒音频下限

- 日期：2026-11-09
- 现象：单次video_avatar提交image_path加audio_path和prompt后，3.75秒驱动音频被服务端拒绝，报OmniHuman v2至少4秒。
- 根因：本地model记账为auto_photo_audio_kling_avatar但未传API model；自动路由实际选中OmniHuman v2，既定短音频无法满足下限。
- 处理：保留server_task_id，不重复生成或擅自补音频；写failed并建议主对话确认Kling显式路由，或授权在原音频末尾补静音到4秒以上后新任务。
- 状态：open

- 再犯 2026-11-09：video_avatar用image_path+audio_path传3.75秒音频被服务端拒绝，错误明确OmniHuman v2最少4秒。
