# 福箱 !5543 叠加到共享主仓（钓鱼复看环境）：还原清单

- 叠加人：linkang-d1；时间：2026-11-13 15:50（北京时间）；leader linkang-64 转达用户同意「找一个 claude 叠加」。
- 主仓：`C:\x3-project`，分支 `local/fishing-review-20261113_100206`（HEAD d2e2edf257f）。没有切分支、没有 stash、没有 checkout 其他文件。
- 来源：`git show 7eee883ebbc:<path>`（df Draft MR !5543），原样覆盖。
- 叠加前核对：4 个文件在主仓工作区都是干净的，和 HEAD 逐字节一致（HEAD 版本与 df 基线 482c26fa931 相同，钓鱼改动没碰）。

| 文件 | 叠加前 | 备份 | 叠加后 blob |
|---|---|---|---|
| client/Assets/Scripts/UI/Actv/UIActvCrafting.cs | HEAD blob d0b5863b97，干净 | `D:\X3_fubox_overlay_20261113\before\client\Assets\Scripts\UI\Actv\UIActvCrafting.cs` | 9940403d00 |
| client/Assets/Scripts/UI/Actv/UIActvCraftingFrostPreview.cs | HEAD blob 1f4c60c0fb，干净 | `D:\X3_fubox_overlay_20261113\before\client\Assets\Scripts\UI\Actv\UIActvCraftingFrostPreview.cs` | cfc8c6ad56 |
| client/Assets/Scripts/UI/Actv/UIActvCrafting.TapAssist.cs | **原本不存在** | 无 | a591d5d276 |
| client/Assets/Scripts/UI/Actv/UIActvCrafting.TapAssist.cs.meta | **原本不存在** | 无 | de2e8686bf |

## 还原
```bash
cd /c/x3-project
git checkout HEAD -- client/Assets/Scripts/UI/Actv/UIActvCrafting.cs client/Assets/Scripts/UI/Actv/UIActvCraftingFrostPreview.cs
rm client/Assets/Scripts/UI/Actv/UIActvCrafting.TapAssist.cs client/Assets/Scripts/UI/Actv/UIActvCrafting.TapAssist.cs.meta
```
（前两个文件叠加前就等于 HEAD，所以 `checkout HEAD` 和拷回 before 备份等价。）还原后 Unity 需要重编一次。
判据：`git status --porcelain -- client/Assets/Scripts/UI/Actv/UIActvCrafting*` 为空。

## 运行时副作用
- 测试号 32660（本地服 3080）用 GM 加了福箱钥匙 1242 用于开箱，详见验证记录。没碰 32448，没调服务器时间。
