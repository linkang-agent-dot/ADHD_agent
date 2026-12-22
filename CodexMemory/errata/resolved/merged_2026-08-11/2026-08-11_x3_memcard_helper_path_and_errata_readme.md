# X3 纪念卡 Helper 与 errata README 路径误判

- 日期：2026-08-11
- 任务：纪念卡功能实现预研
- 现象：按旧检索摘要读取 `Assets\Scripts\UI\Date\UIHelper.MemorialCard.cs` 失败；随后误读 `errata\open\README.md` 也失败。
- 根因：未先用 `rg --files` 验证真实路径；Helper 实际归在 `Assets\Scripts\UI\Tools\`，errata 规范 README 实际在 `errata\README.md`。
- 处理：改为先做精确文件名检索，再读取真实路径；本次后续使用 `Assets\Scripts\UI\Tools\UIHelper.MemorialCard.cs` 与 `CodexMemory\errata\README.md`。
- 状态：open

- 再犯 2026-08-12：直接读取 Assets/Scripts/UI/Date/Auto_UIMemorialCard.cs 报路径不存在

- 再犯 2026-08-17：将 client\\Assets\\Scripts\\UI\\UIHelper* 作为 rg 路径参数导致 Windows 路径语法错误，并遮蔽后续文件读取

- 再犯 2026-08-20：直接读取Assets Scripts UI下UIHelper.Hero.cs时报文件不存在

- 再犯 2026-08-26：rg --files Tools def scripts 因仓根不存在def目录报os error 2

- 再犯 2026-08-28：在配置 worktree 中把不存在的 Tools/gen_i18n 和 scripts 一并传给 rg --files，产生路径不存在错误

- 再犯 2026-10-31：代码查询凭目录推测UIHelper和Setting路径，多次遇到不存在

- 再犯 2026-11-02：搜索时猜Assets/TFW和UI/Helper不存在，rg报os error2

- 再犯 2026-11-04：依据审查代理给的UIHelper.Activity.cs文件名猜到UI/Helper，真实层级不是该目录导致读取失败

- 再犯 2026-11-17：下载WOS预览时helper断言items字段失败，输入是files详情响应。

- 再犯 2026-11-21：rg --files已经列出真实static工具，但并列rg又传了两个猜测的attach文件名，均不存在。
