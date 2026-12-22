# PIL_RGBA差分默认只看alpha误报RGB零差

- 日期：2026-11-12
- 现象：PNG重编码验证最初用RGBA差分getbbox判为零，逐通道发现RGB有1级舍入差并已更正回报
- 根因：Pillow_RGBA_getbbox默认alpha_only，alpha相同会隐藏RGB差异
- 处理：逐通道检alpha与RGB，另在黑白海蓝背景实际合成比较，量化1_255舍入，不宣称PNG字节或原始RGB零差
- 状态：已修正

- 再犯 2026-11-19：直接view_image透明PNG出现斜切与邻图残色，误称多数源图缺块。
