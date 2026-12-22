# AWM queue-timeout必须与wait一起传

- 日期：2026-11-17
- 现象：首次AWM提交在CLI参数校验处返回awm: --queue-timeout needs --wait，未产生job或借机
- 根因：run帮助列了queue-timeout但未直接写配套要求，沿用单独超时参数
- 处理：按错误原文补--wait并保留20s排队上限，失败响应留档，不接管他人设备
- 状态：已修正

- 再犯 2026-11-17：补wait后CLI继续提示--wait needs --require: it waits for an environment, not for a free worker；仍未产生job

- 再犯 2026-11-19：单步提交无响应时状态查询误用了占位任务ID，未取得有效状态。

- 再犯 2026-11-19：S21显式worker重提时CLI拒绝：--queue-timeout needs --wait，未创建任务。

- 再犯 2026-11-19：添加--wait后CLI仍拒绝：--wait needs --require: it waits for an environment, not for a free worker。未创建任务。

- 再犯 2026-11-19：awm run拒绝 --queue-timeout needs --wait

- 再犯 2026-11-19：补wait后又拒绝：wait needs require，wait只等待环境而非空闲worker

- 再犯 2026-11-19：指定queue-timeout但未带wait，CLI拒绝提交。

- 再犯 2026-11-19：补wait后CLI进一步要求require；该组参数仅等待环境，不控制设备或worker排队。

- 再犯 2026-11-19：awm run --queue-timeout 2m返回needs --wait，未提交新job

- 再犯 2026-11-19：加--wait后CLI提示wait needs require，尚未提交job

- 再犯 2026-11-20：单根宽机位任务提交被CLI拒绝未创建job

- 再犯 2026-11-20：增加wait仍拒绝，因为未指定require

- 再犯 2026-11-20：SS R2提交在同步前被CLI拒绝，queue-timeout needs wait；本地设备预登记仍为本窗

- 再犯 2026-11-20：补wait后CLI指出wait needs require；设备指定任务不能用这套环境排队参数

- 再犯 2026-11-20：wait --tail 3被CLI拒绝，未改变原任务

- 再犯 2026-11-20：回收帧Windows编码提交被CLI拒绝，queue-timeout needs wait，未生成任务ID。

- 再犯 2026-11-20：补wait仍被拒绝：wait needs require，它只等环境不管worker空槽；两次CLI拒绝均无任务ID。

- 再犯 2026-11-20：本窗86编码提交前CLI拒绝queue-timeout needs wait，未创建作业

- 再犯 2026-11-20：改为指定node27后保留wait被CLI拒绝，未创建作业

- 再犯 2026-11-20：手动rerun返回新job但旧job retriedAs仍为减号，收编保护断言停下
