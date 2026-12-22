# 新用 UniTask ContinueWith 时漏引 Cysharp.Threading.Tasks

- 日期：2026-08-12
- 现象：Unity 编译报 CS1061，UniTask<Sprite> 找不到 ContinueWith。
- 根因：ContentActions.cs 新增异步 Sprite 加载，沿用了同 partial 文件的写法，但 using 不跨文件共享，当前文件未引入 Cysharp.Threading.Tasks。
- 处理：在当前文件显式添加 using Cysharp.Threading.Tasks，并重新编译。
- 状态：已修正

- 再犯 2026-12-08：S1 R3 首编 CX 类型缺少 using 后已修复源码，但重试脚本过严拒绝 Unity 空闲态
