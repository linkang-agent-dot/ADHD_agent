# AWM no-source不能与workspace组合

- 日期：2026-11-17
- 现象：尝试对lost任务原工作区只读收集时，awm run --no-source --workspace被CLI拒绝：no-source runs without a workspace; drop --workspace，未提交任何任务或借机。
- 根因：把无源任务模式误当已有工作区只读模式；官方总览只说明input交接案例，没有说明互斥。
- 处理：改用原始未变输入目录/相同快照重入原工作区，只运行test -d out收集产物，不带device、不安装或操纵手机；核日志同步为0改动。
- 状态：已修正

- 再犯 2026-11-20：无源Python探针被CLI拒绝：no-source runs without a workspace

- 再犯 2026-11-20：WOS只读包探针提交被CLI拒绝：--no-source runs without a workspace; drop --workspace

- 再犯 2026-11-20：空闲worker Python版本探针被awm拒绝：no-source runs without a workspace

- 再犯 2026-11-20：152和157宽取景派生在runtime-source目录断言失败，尚未提交AWM；两份草稿保留。
