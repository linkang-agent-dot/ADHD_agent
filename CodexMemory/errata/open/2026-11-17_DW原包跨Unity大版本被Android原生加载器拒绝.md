# DW原包跨Unity大版本被Android原生加载器拒绝

- 日期：2026-11-17
- 现象：Unity2022.3.61f1c1播放器运行时18份DW原包全报Invalid serialized file version，loaded_bundles0，0帧
- 根因：DW原序列化文件实际2021.3.58f1，与播放器2022.3.61f1c1版本不兼容；并非补全依赖或替换Shader可消除
- 处理：先完整回收原生日志确认18条同错，停同包集第二款不盲跑；精确SHA和failed runid核验后只卸本次viewer并释放设备，交父agent处理兼容性
- 状态：open

- 再犯 2026-11-20：Unity2022真机LoadFromFile原2019globalgamemanagers.assets整文件容器报Invalid serialized file version
