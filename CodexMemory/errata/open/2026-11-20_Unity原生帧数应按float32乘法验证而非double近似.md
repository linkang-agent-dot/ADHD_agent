# Unity原生帧数应按float32乘法验证而非double近似

- 日期：2026-11-20
- 现象：SS29200145原生269帧合法，但编码器double公式ceil(seconds*12-1e-5)算270帧而空assert阻塞
- 根因：原生Mathf.CeilToInt(float32 seconds*fps)产品为269，Python double产品269.000015258789；固定1e-5不足以匹配原运算
- 处理：编码器改用np.float32乘法再ceil，加入具体帧数断言信息；冻结旧任务不改，只从同一原生job单独重编码145，不重录不改速度/时长
- 状态：已修正
