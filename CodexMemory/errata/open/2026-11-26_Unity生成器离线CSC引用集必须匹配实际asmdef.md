# Unity生成器离线CSC引用集必须匹配实际asmdef

- 日期：2026-11-26
- 现象：离线生成器双基线0错，但原生SmallRandomWheel.Editor编译缺Coffee.UIParticle引用；门禁拒绝旧DLL
- 根因：离线rsp来自更宽的Editor引用集，掩盖专用程序集依赖差异；recompile CLI返回success也不能代替实际编译门禁
- 处理：仅Builder改为反射配置现役UIParticle，不改asmdef；离线移除额外粒子引用再编，原生MVID/failed门禁重新核验后才录
- 状态：已修正

- 再犯 2026-12-02：改 ProtogenCore 后 Pass6 验证器的整目录校验拒绝运行
