# 配置integration临时分支默认pre_push_check缺远端ref

- 日期：2026-08-25
- 现象：pre_push_check --dry-run 按origin/integrate/...取远端ref并报ref失败
- 根因：一次性integration本地分支没有同名远端，默认基线推断不成立
- 处理：按官方参数显式传local source SHA与origin/dev_festival SHA做差异预检
- 状态：已修正

- 再犯 2026-08-26：gdconfig隔离分支运行pre_push_check.py --dry-run时，自动使用不存在的origin/integration分支并退出1

- 再犯 2026-08-27：本地codex分支跟踪origin/dev_festival，但pre_push_check --dry-run硬找origin/codex分支并报remote ref失败

- 再犯 2026-08-27：三个未推送feature分支执行pre_push_check --dry-run时，工具默认寻找origin/同名feature并报ref不存在。

- 再犯 2026-08-31：feature/liuliu-supreme-config-20260831 尚未建立 origin 同名 ref 时，pre_push_check --dry-run 报 remote ref 失败

- 再犯 2026-08-31：当前分支 feature/nile-monopoly-d4-qa-20260831 实际跟踪 origin/qa，但 pre_push_check --dry-run 强拼 origin/feature/... 导致解析ref失败

- 再犯 2026-09-01：QA 临时分支运行 --dry-run 默认寻找 origin/同名分支并报 remote ref 不存在

- 再犯 2026-11-02：新功能分支尚无origin同名分支，pre_push_check默认dry-run解析远端ref失败

- 再犯 2026-11-04：pre_push_check --dry-run默认remote origin/feature不存在 exit2

- 再犯 2026-11-09：pre_push_check --dry-run以origin/feature分支为默认基准，尚未push时解析ref失败exit2

- 再犯 2026-11-11：pre_push_check --dry-run默认查origin/新功能分支，未push时ref不存在而退出1
