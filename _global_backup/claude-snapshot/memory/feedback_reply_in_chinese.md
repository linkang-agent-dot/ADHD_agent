---
name: feedback_reply_in_chinese
description: 所有面向用户的回复（含 Stop hook 收工自检的回报）一律用中文
metadata:
  type: feedback
---

所有面向用户的文字一律用中文，包括回应 Stop hook / 收工自检这类系统提示时的说明。

**Why:** 2026-11-24 收工自检回报写成英文，用户说「说中文呢」。
**How to apply:** 系统提示、hook 文本、工具输出是英文也不跟着切语言；代码标识符/路径保持原样。
