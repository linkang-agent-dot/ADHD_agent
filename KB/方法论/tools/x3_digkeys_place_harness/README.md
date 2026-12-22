# 挖孔摆放 C# 验证 harness（2026-10-16）
用途：把服务端 `ActivityMeta.DigKeys.cs` 的摆放方法**原文抽出**跑现网关卡表，验证不缺件/无重叠/无越界。
1. H.cs 已附（10-16 版方法原文）；服务端改了就重抽：见 memory `project_x3_digkeys_porting.md` 2026-10-16 节（awk 按方法签名抽 RotateDigKeysOffsets / BuildDigKeysPlaceCandidates / SearchDigKeysPlacement / CanPlaceDigKeysCandidate / Shuffle*，`private static`→`public static`，套进 `static partial class H` + RandomUtils 桩）。
2. levels.txt = `关\tR\tC\t障碍r,c;..\tid:shape:allow:mode|..`（由 x3_digkeys_board_sim.py 同口径从 tsv 生成；关卡表变了要重生成）。
3. `dotnet run -c Release -- 3000` → 输出 totalFail / maxBudgetUsed / worstBoardMs。
Python 镜像（快速看各关概率）= `../x3_digkeys_board_sim.py --dfs`。
