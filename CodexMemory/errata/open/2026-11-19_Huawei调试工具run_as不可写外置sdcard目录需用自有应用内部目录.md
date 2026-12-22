# Huawei调试工具run-as不可写外置sdcard目录需用自有应用内部目录

- 日期：2026-11-19
- 现象：并行B在Huawei OXF Android12安装自有工具后，run-as mkdir /sdcard/Android/data/工具包/files报Permission denied，未启动采集；finally已卸工具
- 根因：该机run-as外置存储访问受限；把三星上可用的外置路径写死为跨设备协议不成立
- 处理：只改自有调试工具数据目录为Android getFilesDir，run-as tar/tee在本工具内部目录传原bundle/请求并取原帧，不改设备存储权限、不用root；同机重验后继续
- 状态：已修正
