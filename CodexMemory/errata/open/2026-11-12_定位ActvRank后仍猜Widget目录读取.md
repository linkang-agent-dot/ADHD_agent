# 定位ActvRank后仍猜Widget目录读取

- 日期：2026-11-12
- 现象：rg已返回UI/Actv/ActvRank.cs，但同一命令后续读取了猜测UI/Widget/ActvRank.cs导致路径不存在
- 根因：未使用本轮已发现真路径，仍沿猜测目录读
- 处理：后续读UI/Actv/ActvRank.cs；依赖定位的读取拆后续调用
- 状态：已修正

- 再犯 2026-11-12：本轮再次在定位UIVideoPlayer真路径后仍读猜测UI/Video目录，实际文件在VideoPlay/UI

- 再犯 2026-11-12：批量只读搜索夹带未验证UI/Resource根，真实UI/Tools命中但出现无效根错误

- 再犯 2026-11-13：只读准备GM路径时未验证StorageMeta.cs路径，实际源码按Storage子目录分文件
