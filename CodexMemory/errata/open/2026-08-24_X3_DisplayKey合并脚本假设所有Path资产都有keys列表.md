# X3 DisplayKey合并脚本假设所有Path资产都有keys列表

- 日期：2026-08-24
- 现象：结构化合并跑到Path资产时ValueError: keys行不存在并中止
- 根因：Path_Quarantine等旧格式资产可能不是标准SerializedDictionary keys/values结构，解析器未先探测格式
- 处理：逐文件逐stage探测结构；标准Path走键值并集，非标准格式单独按其序列化字段解析
- 状态：已修正

- 再犯 2026-12-15：已导入视频且路径表末尾有 objPath，编辑器打包校验仍返回 false
