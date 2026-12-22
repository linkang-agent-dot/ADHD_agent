# 临时索引构造提交时PowerShell逗号语法生成空提交

- 日期：2026-08-12
- 现象：为避免主工作区脏改，使用GIT_INDEX_FILE从远端基线构造最小提交时，把git update-index --cacheinfo参数写成逗号连接形式，命令失败但脚本未立即终止，随后生成并推送了一个空提交61ce5339。
- 根因：PowerShell向原生命令传参时逗号形成数组/错误参数格式，且循环没有对update-index退出码做强制中止。
- 处理：已立即用独立参数形式并检查LASTEXITCODE，生成正确提交1e58e374且只含两个目标代码文件；以后临时索引脚本每一步非零即throw，写树前先diff-index断言目标文件集合。
- 状态：open

- 再犯 2026-08-18：为确认单个生成文件状态执行全仓 git update-index --refresh，输出近万条 needs update 并使诊断结果不可读。
