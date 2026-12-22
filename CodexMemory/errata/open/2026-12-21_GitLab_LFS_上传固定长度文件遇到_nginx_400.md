# GitLab LFS 上传固定长度文件遇到 nginx 400

- 日期：2026-12-21
- 现象：batch成功但PUT返回400
- 根因：传入Transfer-Encoding同时requests自动计算Content-Length
- 处理：固定长度上传交由requests设置长度，去除Transfer-Encoding，下载比对通过
- 状态：已修正
