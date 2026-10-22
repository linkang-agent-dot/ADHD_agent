# 个人Seedance接口漏查项目env

- 日期：2026-08-14
- 任务：用户要求个人Seedance接口直出
- 现象：只检查了当前进程环境变量并转去浏览器，未先发现avatar-replace项目已有.env和官方方舟接口
- 根因：没有把既有个人媒体项目目录作为接口真源优先检查
- 处理：后续个人Seedance先查avatar-replace/config.yaml与.env，只验证域名和凭证存在性不输出密钥；严禁GRFal
- 状态：已修正
