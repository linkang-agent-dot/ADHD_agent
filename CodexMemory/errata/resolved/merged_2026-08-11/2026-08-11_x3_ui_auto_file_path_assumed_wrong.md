# X3 UI Auto 代码路径假定错误

- 日期：2026-08-11
- 场景：读取 UIMemorialCard 自动绑定代码。
- 错误：猜成 `Scripts/UI/Date/UIMemorialCard.Auto.cs`；实际是 `Scripts/UI/Gen/Auto_UIMemorialCard.cs`。随后一次零命中 `rg` 又未先归一化 exit 1。
- 影响：只读命令失败，没有修改代码。
- 教训：X3 UI 自动代码统一先在 `Assets/Scripts/UI/Gen/Auto_<UI>.cs` 查；不确定时用 `rg --files Assets | rg 'Auto_<UI>\\.cs$'`，零命中显式转成功。
