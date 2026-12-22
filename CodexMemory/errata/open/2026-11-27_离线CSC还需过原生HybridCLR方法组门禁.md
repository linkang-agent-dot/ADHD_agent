# 离线CSC还需过原生HybridCLR方法组门禁

- 日期：2026-11-27
- 现象：HeroSkinChroma五处List<int>.Contains方法组传委托触发HotFixILPostProcessor AOT泛型错误
- 根因：纯CSC不跑Unity ILPP，AOT泛型方法组委托在真机可能MissingMethodException
- 处理：改为本程序集lambda包装，同原生ILPP重编验证，严禁加Skip特性绕过
- 状态：已修正
