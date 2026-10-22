# X3配置worktree整包ProtoGen与旧客户端生成代码不兼容

- 日期：2026-08-26
- 现象：将配置worktree的完整ProtoGen同步进当前客户端后，多个界面读取配置报InvalidProtocolBufferException与end-group tag异常
- 根因：当前客户端工作区生成的配置C#代码版本与该配置worktree整包schema不一致；服务端匹配构建可用，但客户端不能直接跨版本整包覆盖
- 处理：客户端恢复其原始ProtoGen整包；本案头衔用正确prefab默认图，并让DK有效时才覆盖，避免为单图问题跨版本替换配置包；3080服务端保留与其构建匹配的整包
- 状态：已修正
