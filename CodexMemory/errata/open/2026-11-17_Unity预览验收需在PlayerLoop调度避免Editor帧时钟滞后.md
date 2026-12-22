# Unity预览验收需在PlayerLoop调度避免Editor帧时钟滞后

- 日期：2026-11-17
- 现象：直接从Editor桥执行OnPreview时状态触发但Q2/Q3横幅未渲染，录像复看发现静态断言假绿。
- 根因：EditorApplication.update的反射调用与游戏PlayerLoop时序不同，Show读取的Time.unscaledTime可能滞后；短警报还未画出就过期。
- 处理：测试通过UniTask.Yield PlayerLoopTiming.Update再调用真实预览；记录realtime/unscaledTime相差约12到15ms；重录v3四品质真帧均可见，没有修改产品代码来迎合测试。
- 状态：已修正
