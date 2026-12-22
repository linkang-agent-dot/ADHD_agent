# SBS验收用输入前快速seek导致alpha错帧误判

- 日期：2026-08-25
- 现象：ffmpeg -ss置于-i前抽取SBS中帧时右侧alpha mask出现大面积缺失；将-ss置于-i后精确解码同时间点则mask完整
- 根因：输入前快速seek在该H264 SBS文件上产生颜色与alpha侧不同步/错误参考帧，不能用于逐帧验收
- 处理：SBS首中尾验收统一使用ffmpeg -i input -ss t -frames:v 1，或select按帧号顺序解码；已对2.5s精确复验通过
- 状态：已修正

- 再犯 2026-08-25：三个SHA256完全相同的PNG被view_image显示成完整SBS、缺mask、近全黑三种互斥画面

- 再犯 2026-08-31：用无限color源与有限视频hstack并只加输出-shortest，SBS仍把末帧重复到44秒以上
