# 跨exec子进程未继承上次加载的GitLab token

- 日期：2026-11-02
- 现象：前一次Python只在进程内从User环境加载token，下一次独立exec直接导入gitlab_mr报缺环境变量。
- 根因：functions exec的shell进程互不继承前次临时环境；误以为前次token注入持久。
- 处理：每次GitLab命令在同一shell从User环境加载到进程，真实API验证后再修改，不输出token。
- 状态：已修正

- 再犯 2026-11-03：新exec进程直接import gitlab_mr，缺process环境token而退出；当前用户持久环境实际有token

- 再犯 2026-11-04：gitlab_mr.py list提示缺GITLAB_TAP4FUN_TOKEN，实际用户级环境变量已配置
