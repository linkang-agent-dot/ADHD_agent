# GUI inspection preparation falsely recognized as source write

- 日期：2026-12-09
- 现象：An evidence-only PowerShell command populated inspection from existing runtime layouts and copied four source files outward for backup, but GUI_SOP reported inspection missing and intercepted it as a product edit.
- 根因：Command matcher recognized literal UI paths and write_text in an evidence-only command.
- 处理：Build the actual inspection and run inspect separately, then write product files only after the gate passes.
- 状态：已修正
