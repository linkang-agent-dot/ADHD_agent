# Unity二进制TextAsset头的surrogate需转义再交付JSON

- 日期：2026-11-18
- 现象：Spine skel头含UnityPy保留的surrogate字节，非ASCII JSON输出UTF8落盘失败。
- 根因：把二进制TextAsset头当普通Unicode写出；原件仍完整未变。
- 处理：交付normalize对不可编码surrogate使用明确反斜线转义；保留原bundle SHA，Spine版本ASCII头单独记录，不改源资源。
- 状态：已修正
