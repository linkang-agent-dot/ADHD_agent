# 合入新Framework源码后离线编译引用旧框架DLL

- 日期：2026-11-04
- 现象：最新dev_festival代码调用新缓存/模拟内存接口，复用旧冻结Framework DLL报9条缺成员；Framework重编又报旧FrameworkConfig缺常量
- 根因：业务源码与框架依赖版本不一致，不是海妖合并丢代码
- 处理：同一冻结tree按FrameworkConfig→Framework→GameMainLogic重编，8/606/7423源均exit0零错；扩展冻结RSP工具assembly/source-root；不修改业务源码适配旧DLL
- 状态：已修正
