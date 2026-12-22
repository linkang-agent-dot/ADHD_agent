# 小文件读取助手对原UnityBundle误走JSON解码

- 日期：2026-11-18
- 现象：LA aura原小bundle已下载后，fetch公共小助手无parse分支，将UnityFS按UTF8 JSON解码报UnicodeDecodeError。
- 根因：复用原仅JSON manifest助手时未区分下载二进制。
- 处理：下载helper增加parse参数，原bundle使用parse=False并复用已落盘字节，不重下、不绕工具。
- 状态：已修正
