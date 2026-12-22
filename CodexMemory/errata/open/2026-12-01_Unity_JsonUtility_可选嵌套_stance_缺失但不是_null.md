# Unity JsonUtility 可选嵌套 stance 缺失但不是 null

- 日期：2026-12-01
- 现象：Stage2B 报 Missing FBX path/hash；该字符串来自 ResolveFile，雪怪没有单独 stance
- 根因：JsonUtility 会实例化未填写字段的嵌套对象，非 null 的默认占位误走 stance 校验
- 处理：只允许雪怪的空 stance 回源主 FBX idle，胡桃夹子与坎卜斯明确仍校验 stance 路径、字节数与 SHA
- 状态：open
