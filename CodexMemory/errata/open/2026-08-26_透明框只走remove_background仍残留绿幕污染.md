# 透明框只走remove_background仍残留绿幕污染

- 日期：2026-08-26
- 现象：凌霜至尊专用列表框抠图后在金线、星芒和黑纱边缘出现明显绿色光边与绿色线条
- 根因：任务最初只配置 remove_background+resize，未复用当天已验证的HSV黄绿边缘去污染流程；绿幕颜色已经混入半透明RGB，单纯去背景无法清除
- 处理：同任务改为 remove_background 后接 hsv_yellow_green_edge_decontamination_preserve_alpha，alpha逐像素保持，黑/白/暖灰三底验收且高饱和HSV55-170可见像素归零
- 状态：已修正
