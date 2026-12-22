# final1验收阻断与两榜修正

主对话最关心：哪些画面能交leader审，哪些必须修后重拍。本轮final1的两榜不能验收通过；成就与鱼竿可审。两榜离线修正已写稳，等root集中编译/新实机，不用旧图冒充通过。

## 新实机只读结论（QA32660，1a1ce532）

06-daily/07-world/08-achievement/09-rods.png和json均在落盘后核过两次长度及修改时间稳定，再亲看。

- 世界榜BLOCK：羊皮内标题、页签、Close、头像、昵称、列标题和提示全部集中中心(540,938)。文字实际已为“世界排名”和“积分达到10,000可上榜”，但布局不可读；不能提交为已还原。
- 日榜BLOCK：真实两名玩家及7,989/1,458积分可读，门槛1,200正确；Tabs真实父GridLayoutGroup强制Tab1/2回y700、宽440，横压第二榜行。原生行底仍黄/浅米，白名对比不足。
- 成就可审：居中羊皮、原木桌、真实1~4级奖励与原生价格已显示；第4行底部截断是可滚动内容边界，不据单图判缺奖励。该QA已高等级，所以2/3级都显示限购1次和真实金色价格，不能拿网页低等级灰锁示例判错。仍待实测完整滚动、点击与非501恢复。Close仍是旧金色X，标题说明、奖励框与web不完全同形。
- 鱼竿可审：标题深描边、完整长铭牌无孤字已真实显示；第二档价格灰，最高档已购买、全购入口隐藏。QA已买最高竿，不将当前第一/二/三档组合状态误报锁BUG；点击顺买仍依root业务实测。描述尾短行、真实杆图与web示意杆、重复跳过动画（两端共有）属已知可审残差。

## 两榜根因的真实证据

1. world prefab Root/Animation：anchor/pivot(.5,.5)，anchoredPosition(0,22)，size(1020,0)，带VerticalLayoutGroup/ContentSizeFitter；In动画Scale duration0.4、isFrom=1、optionalBool0=1、endValueFloat=0。虽然endValueV3为.5，DOTweenAnimation.cs346明确uniform选Float，因此从0缩放进入。
2. UIBase.Show先调用mActiveHandler.Show，再OnShown；UIActiveHandler.Show同步启动PlayShowAsync。前版在OnShown立即做mScreen→Animation子层矩阵逆变换，动画零缩放使to不可逆，目标坐标归零。最终BG也只在parent中心，所有子节点集中(540,938)，与实际截图一致。
3. UIAnimation.IsAnyPlaying以anim.tween!=null && IsPlaying判断；本次复用此规则，而非猜固定等待时间。
4. daily Tabs真实GridLayoutGroup cellSize440×80、spacing20，控制Tab子Rect。前版只改子框未停父Grid，后续布局刷新覆盖。TFWTabGroup.Start/TFWTab只改选中、页显隐及子节点显隐，不写Rect；不能为了修坐标删事件组件。
5. 日榜行背景真路径Anim/Bg，前版只找Anim/BG；大小写差异使褐色调色没应用。世界积分列也发现错误复用“获得鱼币”键，改回日榜同一积分键。

原生prefab实际字段：两榜block-prefab-owner.json；world prefab原样只读snapshot；新实机111个有父链节点：两榜block-inspection.json。根账本inspect本轮仍passed=true/errors=[]。

## 实际修正（04:36写稳，仅原owned4文件）

- UIWorldTrendRank.cs：OnShown表现hook改为ScheduleFishingOverallRankStyle。
- UIWorldTrendRank.FishingGame.cs：仅有效501+匹配OVERALL_POINT启动可取消异步；先NextFrame，再等待本Root/Animation实际DOTweenAnimation结束，校验hide token和Data仍匹配，ForceRebuild后应用原批准几何。保留原生入场/关闭动画和所有排行业务，不改变公共控件，不写固定延时。窗口关闭/切换会取消，不把旧请求套到另一活动。
- FishingWeightRank.WebRestore.cs：仅501实例禁用Tabs父布局组/Fitter，由本样式设置父框(536,382,636,82)和两个子框；TFWTabGroup/监听/数据保留，Undo还原父Grid。
- FishingGameSubviewStyle20261113.cs：真实Bg路径优先、BG为旧备；世界榜本实例头像按Root实际尺寸缩到85，避免只改父Rect后固定大小Root仍巨大；世界积分列标题复用TXT_GuildRegatta_RankScoreUnit。

门槛始终保留真实MinScore绑定：world2086=10000，daily=1200。根已核server Lifecycle.PublishFishingRankScores也用该配置过滤；未动数值、协议、奖励、领奖或支付。

## 验证与交接

- 当前分支feature/fishing-web-restore-df-20261112。
- owned4源diff --check exit0；55增/3删；四文件新指纹见两榜block修正-source-sha.json。
- 无新增源/meta/LC/资源，没有修改成就、鱼竿、主界面、图鉴、篮选、公共组件或prefab。
- 未编译、未进Unity、未调bridge/GM、未动主仓、未提交。旧final1图证明阻断，不能证明本修正通过。
- 已即时记录Codex errata：零缩放入场计算跨层坐标、遗漏父Grid控制；当前状态已定位，须等新实机才记修复通过。

root下一步：集中编译4源，重开world等待原入场结束后取图，检查title/Close/双页签/门槛/头像/名字/列头不叠；日榜检查页签在门槛上方且不压榜行、行背景和白名可读，再切排名奖励→榜单验证TFWTab不重置位置。最后关窗重开及非501共享窗恢复。若新实机仍出现必失败项，立即报告，07:00回退门限保持root裁定。
