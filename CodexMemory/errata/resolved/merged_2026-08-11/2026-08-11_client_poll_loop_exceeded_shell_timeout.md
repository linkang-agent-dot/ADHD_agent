# client.py 登录轮询超过外层 shell 超时

- 日期：2026-08-11
- 任务：X3 纪念卡升级 UI Play Mode 验证
- 现象：9 次 `client.py eval` + 5 秒间隔的循环被外层 60 秒 timeout 终止，未返回最终状态。
- 根因：每次 HTTP 客户端调用本身有发现与请求耗时，循环总时长不是单纯 9×5 秒，外层预算不足。
- 处理：改成单次、分段查询当前状态；需要轮询时按实际单次耗时计算总预算，并让每段在 60 秒内结束。
- 状态：已修正

- 再犯 2026-08-27：EnterPlaymode 后紧接 eval，client.py 在HTTP读响应阶段TimeoutError
