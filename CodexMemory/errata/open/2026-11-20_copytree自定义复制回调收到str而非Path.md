# copytree自定义复制回调收到str而非Path

- 日期：2026-11-20
- 现象：本地原帧复用helper在src.resolve处AttributeError，建了空目标目录未复制原文件
- 根因：未统一shutil.copytree回调参数类型为Path
- 处理：回调首行Path转换；允许只续本次同源未完成目录，已有文件须字节SHA一致且不覆盖
- 状态：已修正

- 再犯 2026-11-21：隔离测试read函数收到manifest字符串路径时调用read_text报AttributeError，尚未触及生产overlay
