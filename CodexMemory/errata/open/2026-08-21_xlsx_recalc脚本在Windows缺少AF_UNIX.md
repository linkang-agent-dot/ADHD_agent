# xlsx recalc脚本在Windows缺少AF_UNIX

- 日期：2026-08-21
- 现象：scripts/recalc.py调用socket.AF_UNIX时报AttributeError，无法在Windows完成重算
- 根因：xlsx skill的soffice shim检测假定socket.AF_UNIX存在，当前Python314 Windows不支持该属性
- 处理：工作簿已正常生成；改用本机Excel COM或LibreOffice直接重算保存，并单独扫描公式错误
- 状态：已修正

- 再犯 2026-09-01：搜索UIActvLaborGacha源码时把Scripts\\UI\\Actv\\UIActvLaborGacha*作为路径参数，Windows报os error 123
