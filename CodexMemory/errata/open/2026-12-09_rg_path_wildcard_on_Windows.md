# rg path wildcard on Windows

- 日期：2026-12-09
- 现象：rg on literal UIBtnPurchase wildcard path returned OS error 123 during read-only inspection.
- 根因：rg file paths on Windows do not expand wildcard arguments.
- 处理：Use rg -g filters on the existing Gift directory, or pass specific full filenames.
- 状态：已修正
