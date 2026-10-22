# DebugUtils invoke-chain调用GetComponent重载歧义

- 日期：2026-08-26
- 现象：invoke-chain步骤GetComponent:call:TFW.UI.TFWImage报3个重载歧义
- 根因：invoke-chain step语法无法提供argTypes，GetComponent存在Type/泛型/String三个重载
- 处理：拆成单步invoke并显式--arg-types System.Type或System.String，再用返回instanceID继续查询
- 状态：已修正
