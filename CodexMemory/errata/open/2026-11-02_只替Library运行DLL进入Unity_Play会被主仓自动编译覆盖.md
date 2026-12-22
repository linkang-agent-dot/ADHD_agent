# 只替Library运行DLL进入Unity Play会被主仓自动编译覆盖

- 日期：2026-11-02
- 现象：eae候选DLL域重载成功后进入Play自动重编，SHA由c8c829变6a4768，未开始QA交易
- 根因：Unity进入Play检查源依赖，离线替换ScriptAssemblies缓存不能保证Play沿用该DLL
- 处理：按已批准失败分支退出Play并逐字节恢复DLL/PDB/4prefab及meta，不覆盖主仓C#，恢复旧3080，记录阻塞
- 状态：open

- 再犯 2026-11-17：读取同包CanvasScaler字段时，m_前缀筛选把m_Canvas等3个运行时私有字段也纳入，预期字段顺序断言失败；未据失败解码或点击。
