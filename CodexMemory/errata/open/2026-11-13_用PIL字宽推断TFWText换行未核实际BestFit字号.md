# 用PIL字宽推断TFWText换行未核实际BestFit字号

- 日期：2026-11-13
- 现象：标题已缩104宽但实机仍5+1，原24号PIL测宽不能证明运行24号
- 根因：TFWText中文BestFit实际缩20号，5字100px仍放得下104宽；首轮未读取used/lines
- 处理：以真实TextGenerator used/lineStarts/charWidth定位；仅cn/zh该标题固定24，其他语保持自适应。以后字号布局核原生used而非只看stored或PIL
- 状态：已修正
