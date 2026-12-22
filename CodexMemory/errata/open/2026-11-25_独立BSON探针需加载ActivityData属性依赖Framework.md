# 独立BSON探针需加载ActivityData属性依赖Framework

- 日期：2026-11-25
- 现象：真实ActivityData序列化反射属性时缺Framework.dll
- 根因：只引用GameMainLogic/Protobuf/Bson，未引入真实运行时属性依赖
- 处理：配置冻结引用目录动态Assembly解析，保持真实程序集不造替身
- 状态：已修正
