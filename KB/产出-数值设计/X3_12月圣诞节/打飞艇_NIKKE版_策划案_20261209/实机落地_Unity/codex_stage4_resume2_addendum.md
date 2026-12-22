# 续跑：第 7~20 条（C 盘红线后恢复）

用户原话：「继续，可以考虑后台跑unity」「做的差不多再弄实机」。

现状：你上一轮第 7~20 条已离线编译 0 错、导表成功，47 条改动在 worktree（另有 D 盘应急续做包）。18:42 C 盘撞 0.8G 红线，Unity/6870 已停、主仓已按 129 条基线还原。现在 C 盘约 8.6G 空闲，分支仍是 ea6d1faa。

## 执行顺序（严格）

### 阶段 A：先把能离线做的全部做完（不开交互 Unity、不起 6870）
1. 核对 worktree 47 条改动完整（与应急续做包比对），缺了就从 zip 补。
2. 需要 Unity 的步骤（prefab 重建、资源导入、Editor 脚本生成节点、编译校验）一律用 **后台 batchmode**：`Unity.exe -batchmode -quit -projectPath ... -executeMethod ... -logFile E:\CodexTemp\xmas_cannon_stage4\batch_*.log`，不弹窗、不抢前台。启动前把该进程的 `TEMP`/`TMP` 指到 `E:\CodexTemp\unity_tmp`，日志、截图、录屏、中间产物全部写 D:/E:，不写 C:。
3. 共享 Unity 规则照旧：读、写登记分两条命令；用 batchmode 前同样要拿 unity + main_repo 占用、按基线 overlay、备份。
4. 离线能出的验收先出：
   - prefab 节点树对照（推币机原件 vs 我们）；
   - 07_连击 / 08_积分宝箱HUD / 09_击沉 的 batchmode 渲染截图（能用 RenderTexture/Camera.Render 出图就出）；
   - 540×960 区域冲突表复核；
   - 音效 12 个是否都挂上、引用路径对不对。
5. 阶段 A 结束：提交并推送到 feature/xmas-cannon-nikke-df-20261212（MR !7210 保持 Draft），报告里列出「离线已验 / 待实机验」两栏。

### 阶段 B：差不多了再上实机
- 阶段 A 全部完成、提交后，再开 Unity（仍用后台 `-batchmode` 不可行的部分才开窗口，开窗口也要最小化、不抢前台）+ 6870，跑实机交互、录屏（04_连击_优化、05_对照NIKKE 带游戏音轨等）、帧时间统计、炮口 ≤3px 复核。
- 活动实例若过期（22:49），按之前的 GM 重新部署。

## C 盘护栏（新增，比上轮严）
- 每 5 分钟、以及每次 Unity 刷新/导入前后各查一次 C 盘。**低于 3G 就暂停新导入**，先清你自己产生的 C 盘临时文件（只清你本轮产生的，例如 Unity 的 Temp 目录、你写的临时文件；不删别人的东西）；**低于 1.5G 直接停 Unity 并按 restore_stage4.py 还原**，写报告等人。
- 不再等到 0.8G 才停。

## 结束条件
- 报告写回 Stage4_优化_报告.md，末尾带【进度】块。
- 无论阶段 B 是否完成，最后都要：停 Unity/6870、`python E:\CodexTemp\xmas_cannon_stage4\restore_stage4.py` 还原、释放登记。
