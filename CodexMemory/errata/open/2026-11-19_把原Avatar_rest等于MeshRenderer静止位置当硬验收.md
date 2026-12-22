# 把原Avatar rest等于MeshRenderer静止位置当硬验收

- 日期：2026-11-19
- 现象：LastZ基础001/002/004原链齐全却被额外rest=rawMeshRenderer硬断言挡住；002 G_rest乘bind近单位但SMR自身局部偏移导致假失败
- 根因：混淆bind pose、Avatar默认rest和普通MeshRenderer世界链；SMR最终世界蒙皮按骨World乘原bind，不能硬套meshTransform
- 处理：逐款强验精确原runtime Animator Avatar PPtr、原run、完整hash/权重/bind和有限全帧；rest对比保留为诊断，不归零或改原源，视觉PASS仍等render-go后审
- 状态：已修正
