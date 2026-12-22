# GRFal describe_media 对视频只返回 vid

- 日期：2026-08-11
- 任务：女款凉感防晒衣抖音素材全片分析
- 现象：`describe_media` 上传本地 MP4 后返回 `{"result":"vid:...","success":true}`，没有按 prompt 输出视频分析；按 skill 要求查服务日志又因缺少 `grfal:logs:read` 返回 403。
- 根因：当前 `describe_media` 视频分支疑似只完成媒体登记/上传，未执行描述模型；现有 token 也无日志读取权限，无法从服务端继续定位。
- 处理：不把 `vid:` 当分析成功，改用本地全片定频抽帧 + faster-whisper 音轨转写形成可审计证据。
- 状态：open

- 再犯 2026-08-14：人物-only Seedance视频已success，但主对话未立即派SBS，用户再次追问进度

- 再犯 2026-08-21：调用call_grfal.py --view-logs查询指定结果ID返回HTTP 403，需要grfal:logs:read scope。

- 再犯 2026-08-27：GRFal remove_background 的RGBA统计通过，但官方mask吞掉主城外圈半透明水花，初步几乎按success收口，用户目视纠正。

- 再犯 2026-11-13：generate_video后端900秒仍下载生成的视频，完整任务信封无outputs/provider URL，日志403缺grfal:logs:read

- 再犯 2026-11-16：harvest任务submit-only在30秒超时，返回submitted_maybe=true，无服务端ID。
