# 原包剥离MonoBehaviour类型树不能直接完整读取

- 日期：2026-11-20
- 现象：SS原URP资产PPtr.read提示564字节只读60字节；早先环境探针吞掉相同解析异常会误导为0个匹配脚本
- 根因：原data.unity3d剥离了自定义字段类型树，完整read不是安全的脚本身份查询
- 处理：只用check_read=False读取明确标注的MonoBehaviour原生基头并按原m_Script取MonoScript身份；不将基头当完整自定义字段，不再吞异常冒充扫描完整
- 状态：已修正
