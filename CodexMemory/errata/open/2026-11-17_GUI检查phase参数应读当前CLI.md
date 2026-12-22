# GUI检查phase参数应读当前CLI

- 日期：2026-11-17
- 现象：gui_sop check传final被拒绝，实际仅inspect与finish
- 根因：读参数源码与调用并行，未等源码结果即套用记忆参数
- 处理：将依赖顺序改为先读后调用，改为finish；没有改动游戏或原始证据
- 状态：已修正

- 再犯 2026-12-04：R7 inspect 已通过但 GUI_SOP 拦截写入

- 再犯 2026-12-10：本机 gui_sop.py 没有 inspect 子命令，内联只读检查脚本被布局写闸门识别为待修改源。
