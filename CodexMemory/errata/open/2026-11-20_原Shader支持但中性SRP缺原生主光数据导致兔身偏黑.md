# 原Shader支持但中性SRP缺原生主光数据导致兔身偏黑

- 日期：2026-11-20
- 现象：10022原自动管理器全周期已录、无粉材质，兔身却近黑，与原灰粉BaseMap不符；只加LightData旗标仍黑
- 根因：原CharactorV1 GLSL将直射光乘unity_LightData.z；宿主仅设全局MainLight变量，没有供native culling实际发现的方向光，也漏原URP LightData/OcclusionProbe旗标
- 处理：先读原Shader及原URP GetPerObjectLightFlags；统一补旗标并让同一中性白方向光进入原生剔除，V28真机native_visible_lights=1、灰身粉耳恢复，原材质Shader不变。证据LastWar原管理器_第十三批PP3_0755，旧V26/V27保留不计合格。
- 状态：已修正
