# 配置integration临时分支默认pre_push_check缺远端ref

- 日期：2026-08-25
- 现象：pre_push_check --dry-run 按origin/integrate/...取远端ref并报ref失败
- 根因：一次性integration本地分支没有同名远端，默认基线推断不成立
- 处理：按官方参数显式传local source SHA与origin/dev_festival SHA做差异预检
- 状态：已修正

- 再犯 2026-08-26：gdconfig隔离分支运行pre_push_check.py --dry-run时，自动使用不存在的origin/integration分支并退出1

- 再犯 2026-08-27：本地codex分支跟踪origin/dev_festival，但pre_push_check --dry-run硬找origin/codex分支并报remote ref失败

- 再犯 2026-08-27：三个未推送feature分支执行pre_push_check --dry-run时，工具默认寻找origin/同名feature并报ref不存在。
