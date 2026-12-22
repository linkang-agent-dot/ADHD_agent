# UI Extensions命名空间导致Gradient类型歧义

- 日期：2026-08-26
- 现象：UIHeroName加入文字渐变后Unity编译报CS0104，Gradient同时命中UnityEngine.UI.Extensions.Gradient与UnityEngine.Gradient。
- 根因：文件同时using UnityEngine与UnityEngine.UI.Extensions，却使用了未限定的Gradient类型名。
- 处理：将实例化类型显式写为UnityEngine.Gradient后重新编译。
- 状态：已修正

- 再犯 2026-10-31：首次离线编译CS0246，LoopHorizontalScrollRect类型未找到。
