# Final screenshot comparison repeated the staging path

- 日期：2026-12-09
- 现象：Pillow visual comparison wrote to nonexistent fix1/fix1 path.
- 根因：Script joined fix1 onto a PowerShell argument already pointing to the fix1 directory.
- 处理：Use the verified absolute stage argument directly before reading and writing review artifacts.
- 状态：已修正
