# 图片尺寸探测误把 Unity meta 当图片

- 日期：2026-08-11
- 任务：X3 双至尊开箱背景资源生成前规格核对
- 现象：按文件名正则筛选 `box_bg` 时同时命中 `.png.meta`，随后 `System.Drawing.Image.FromFile` 对 meta 文本报无效图片错误。
- 根因：只按名称匹配主题词，没有同时限定扩展名为 `.png`。
- 处理：后续图片枚举固定先筛 `Extension -eq '.png'`，再做主题名匹配；本次有效 PNG 的 540×960 规格已正常取得。
- 状态：已修正

- 再犯 2026-11-09：官方DK工具已复制图但ensure_meta因稀疏目录没有png.meta而退出

- 再犯 2026-11-09：横幅验证把交付清单内.bytes.meta也作为导表输出查找，断言失败。

- 再犯 2026-11-20：最终口径准备脚本读取1052 cycle/probe失败，业务尚未落盘

- 再犯 2026-11-21：只读预检在原索引resource_keys缺model_world时停止，未apply

- 再犯 2026-12-09：R14 录制中生成接触表时报 image file is truncated
