# 周年垂钓台GMAddItem触发服务端CreateFurniture空引用

- 日期：2026-08-31
- 现象：执行!gm @29002 GMAddItem 151104 1 0返回errCode=11，调用链在FurnitureMeta.CreateFurniture line258 NullReference。
- 根因：客户端完整拉取后直接按已知Item ID发放，未先验证服务端内存中的FurnitureDecorate 31001094及其创建依赖已热载完整。
- 处理：先检查CreateFurniture第258行依赖和服务端配置实例，再ReloadGameServer/补manifest并验证CItem与CFurnitureDecorate存在，最后重发。
- 状态：已修正
