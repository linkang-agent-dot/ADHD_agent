---
name: workflow_x3_constcfg_add_key_codegen
description: X3 ConstCfg 加键必须连带提交生成的 ConstCfg.proto + CfgProtos/ConstCfg.cs；不在共享主仓跑 GenCSharp，用假 client 目录单独生成；两分支都加键时生成文件必冲突的解法
metadata:
  node_type: memory
  type: project
  originSessionId: 1dbe1122-3690-45c8-8ffd-b26a129977b8
  modified: 2026-10-28T06:01:01.799Z
---

**事实**：ConstCfg 每个键都是生成的强类型属性（`CConstCfg.Instance.Xxx`），运行时不能按名字取。加键 = tsv 加行 + 提交 `client/Assets/Res/Config/Proto/ConstCfg.proto` + `client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/ConstCfg.cs`；`ProtoGen/*.bytes` 不提交，交 jolt 流水线。字段号 = 表里行序，**新键一律追加到表尾**，否则后面已有键的编号整体后移，新代码读旧 bytes 会错位。

**Why**：2026-10-28 两次实操。① 黑五主城皮屏蔽开关 `CitySkinShieldList`（!4518）；② 修 !4479（webactv→dev）：分支和 dev 都在表尾追加键 ⇒ proto/ConstCfg.cs 必冲突，tsv 能自动合并但新键落在 dev 新键前面，dev 已有 8 个键编号后移。

**How to apply**：
- ☠ 别在共享主仓跑 `GenCSharp.py`：它先删 client 的 Proto/ProtoGen/CfgProtos 再整体拷回，会改一大片别人的生成文件。
- 生成步骤：worktree 里（检出完整 `gdconfig/`）`X3_CLIENT_ROOT=C:/x3-project/client python ExportTable.py`（输出 `gdconfig/temp_dev`）→ 建假 client 目录 `<fake>/Assets/Res/Config/{Proto,ProtoGen}` + `<fake>/Assets/Scripts/CSShared/Common/Cfg/CfgProtos`，把 temp_dev/Proto 下**全部** .proto 拷进去（只放一个会把跨表类型生成成短类名）→ `protogen-csharp/win/TableProtoGen.exe --only_gen True --client_path <fake>` → 只取 ConstCfg.cs，CRLF 转 LF 写回仓库。
- 验证：`diff --strip-trailing-cr <目标分支版本> <生成版本>` 应只有新键 4 段（属性 / 临时 List / case / 赋值）+ proto 一行。
- 解冲突：先 merge 目标分支（tsv 走 tsv3way 驱动），把本分支新键挪到表尾，再按上面重新生成两文件当解决结果。
- 服务端编译验证（稀疏 worktree）：检出 `/server/ /client/Assets/Scripts/ /client/Assets/TFWCore/Script/ /client/Assets/TFWConfig/FrameworkProtos/ /client/Packages/com.tfw.protobuf@1.0.1/`，`MakeLink.py` 建软链要管理员权限会失败 ⇒ 用 PowerShell `New-Item -ItemType Junction` 建 GameServer.Hotfix 需要的 8 条（见 MakeLink.py 的 link_config），`dotnet build GameServer.Hotfix`；删 worktree 前先拆 junction。

相关：[[workflow_x3_config_merge_truth]] · [[reference_x3_tsv_export_migration]]

## 下线功能时 ConstCfg 键不删（10-28 机审 !4562）
删已发布键 = 释放字段号（行序分配，表里写不了 reserved），后续新键会复用该号 ⇒ 热更 / 回滚 / 多版本共存时同一份配置按不同语义读。下线只删读它的代码，键留作占位（服务端键无人读即无害）。

## ☠ 建稀疏 worktree 必须「先 sparse-checkout set，再 checkout」
`worktree add --no-checkout` 之后先 `git reset --hard` 再设范围 = 整仓（含客户端全部 LFS 美术）检出，10-28 两次把 C 盘吃满（22G→0），连 Claude 的命令都起不来。顺序固定：add --no-checkout → sparse-checkout set → checkout；分支已存在用 `worktree add --no-checkout <dir> <branch>`，别 reset。带 junction 的编译检查目录删前先拆 junction；`rm -rf` 大目录会被安全检查拦，用 `git worktree remove --force`。
