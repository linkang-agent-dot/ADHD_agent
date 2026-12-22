# DisplayKey检查ref模式与client参数互斥

- 日期：2026-11-02
- 现象：check_dk_integrity.py --client client --ref HEAD返回FATAL两参互斥。
- 根因：只读了脚本头部用法，未核对末尾argparse互斥校验。
- 处理：改--ref HEAD --base origin/dev_festival_11 --fail-incremental，cwd固定各WT；不改工具或绕闸。
- 状态：已修正

- 再犯 2026-11-03：check_dk_integrity以--client和--ref同时传入而退出2
