# SS原始encode record媒体路径相对out目录，不能按发布表绝对路径直接读

- 日期：2026-11-20
- 现象：冲刺小主体复核首轮读取1473原record.json，将29201473/cover.gif直接传Image.open，FileNotFoundError；前三类发布root路径实际为绝对路径。
- 根因：原始编码器record与发布manifest的path语义不同，未先规范化相对根目录。
- 处理：相对路径明确按该encode job/out解析并验证存在，绝对路径原样保留；完成五款复核、原PNG三款六秒封面、真实10款报审和16原静帧，实际输出已验图。
- 状态：已修正
