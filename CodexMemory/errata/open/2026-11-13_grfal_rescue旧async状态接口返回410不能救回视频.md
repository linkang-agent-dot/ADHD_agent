# grfal_rescue旧async状态接口返回410不能救回视频

- 日期：2026-11-13
- 现象：内容审核拦截后按协议运行grfal_rescue.py返回HTTP410 Gone
- 根因：脚本仍使用api/async/status旧接口，现行单信封API为api/tasks；该脚本只抢救image_generation桶不是视频
- 处理：只读现行api/tasks核实completed且result失败无URL，保留任务完整后端ID及错误，不假称有视频或自动重生
- 状态：待修复
