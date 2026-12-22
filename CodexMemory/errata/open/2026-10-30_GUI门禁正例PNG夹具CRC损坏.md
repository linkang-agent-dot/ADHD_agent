# GUI门禁正例PNG夹具CRC损坏

- 日期：2026-10-30
- 现象：独立验收第一轮使用内嵌base64单像素PNG作为结构正例，新门禁Pillow.verify发现其IDAT CRC错误。
- 根因：仅验证PNG文件头而未先完整解码正例素材，沿用未经核验的base64样例。
- 处理：仅在GUI门禁独立测试的正例夹具中改用PIL.Image.new.save生成真实PNG，并先verify；不把合成夹具当GUI实机视觉证据。
- 状态：已修正
