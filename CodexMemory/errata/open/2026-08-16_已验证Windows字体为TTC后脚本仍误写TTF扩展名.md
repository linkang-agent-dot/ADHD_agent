# 已验证Windows字体为TTC后脚本仍误写TTF扩展名

- 日期：2026-08-16
- 任务：生成AI水印精确蒙版
- 现象：Pillow加载C:\Windows\Fonts\msyh.ttf时报cannot open resource。
- 根因：操作前已验证存在的是msyh.ttc，但脚本落地时仍凭习惯写成了msyh.ttf。
- 处理：按已验证真路径改为msyh.ttc，后续路径变量必须直接复用验证结果。
- 状态：已修正
