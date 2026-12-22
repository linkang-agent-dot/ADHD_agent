# FFmpeg retime时fps默认丢掉终点一帧

- 日期：2026-11-16
- 现象：保持57帧循环规格时，按首尾PTS比例缩放后fps默认取整仅输出56帧，规格断言拦住。
- 根因：FPS过滤器默认eof_action=round对末帧舍入，精确端点时间仍可能少一帧。
- 处理：本地-h filter=fps核对后改用fps=24:eof_action=pass和有理数setpts，并按实际落盘ffprobe帧数与完整decode验收；不补冻结帧掩盖动作。
- 状态：已修正
