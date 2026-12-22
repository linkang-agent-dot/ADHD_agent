# AWM fetch失败必须先保留stderr

- 日期：2026-11-20
- 现象：FX7编码passed且7候选，fetch在取完前5根后exit125；包装器check=True未落stderr，缺根因证据
- 根因：collect helper在保存失败输出前抛异常，遮蔽fetch具体错误；不能猜网络或超时
- 处理：改为每次保留stdout stderr result再返回失败；重试同一不可变产物，未完成文件不计合格，必要时只读分根回收
- 状态：已修正

- 再犯 2026-11-20：TET重启后的工具清理核验在pm path返回1时退出，未做任何手机变更，未拿到已卸载证明。
