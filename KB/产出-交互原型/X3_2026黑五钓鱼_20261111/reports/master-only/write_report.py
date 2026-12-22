from pathlib import Path
import json,re
R=Path(__file__).parent;P=R.parents[1];d=json.loads((R/'delivery-summary.json').read_text(encoding='utf-8'));table='| 竿 | 状态 | UI鱼起飞 | 落篓 | 结算出现 |\n|---|---|---:|---:|---:|\n'
for row,label in zip(d['rows'],['普通首获NEW','普通复获','传奇首获NEW']):table+=f"| {row['cast']} | {label} | {row['fish_start']:.3f}s | {row['land']:.3f}s | {row['reward_shown']:.3f}s |\n"
(R/'timestamps.md').write_text(table,encoding='utf-8')
body=f'''# 仅保留钓鱼大师 · 本轮交付

用户最关心的是网页只展示钓鱼大师，而大师自己已有的窗口和钓鱼流程完整保留。**已隐藏入口：鱼币兑换、钓鱼战令、每日补给、钓鱼拼图。** 底部只保留居中的钓鱼大师完整原生页签；原源码和素材保留。

- [当前单文件网页](../../index.html)，{d['html_bytes']:,}字节，SHA `{d['html_sha256']}`。
- [收窄版干净连续录屏]({d['video'].replace(chr(92),'/')})，42.24秒720×1280/25fps，普通2＋传奇1，中间无剪接，无右说明／GM／同步点。正式网页顶部GM保留。
- [大师主界面／补饵／手机对照](scope-contact.jpg)、[实录阶段抽帧](weather-flow-contact.jpg)。
- [当前大师内13项差异](大师范围差异.md)。兑换、战令、每日补给任务和拼图不再算本窗口待对齐范围；以前全活动表只留历史。

{table}
事件时间映射误差约一录屏帧。首竿NEW、第二竿已发现是录前图鉴预置；三次均真实摆钩、本地钓获结算，没有把静态图拼成录像。金币2／2／50仍取真实结果。

## 保留与跳转

大师内世界／每日排名、鱼竿／成就／补饵礼包、额外目标及刷新、鱼篓、储蓄罐、图鉴／选鱼、普通／传奇／首获NEW结算均保留。每日排名是大师的排行窗口，不是被隐藏的每日补给活动。

顶部＋和缺饵此前错误跳往每日补给，此次改为大师内补饵礼包弹窗；沿用现有50／100饵的简化购买数据，关闭后仍在大师。**这是入口归属修正，D04的原生礼包价格／限购／配置状态差异尚未实施。** 未把每日免费补给任务搬入大师，也未发起支付。

## 实现与恢复

`revision-v2/native.js` 的 `MASTER_ONLY=true` 控制展示范围；其它活动的renderPage、业务分支和资源均保留。底部沿用完整native_tabs0，只显示其中整个大师按钮122..230像素，平移到舞台x306；热区同坐标，不重画按钮或裁掉名称。其它活动热区不建立，openTab守卫防止旧入口漏出；MASTER_ONLY=false重建即可恢复旧五页签。

732项内嵌资源数量保持，未删除源码、素材或历史产物。活跃构建仍 `python -X utf8 revision-v2/build_v2.py --only-delivery`，不能用根V1构建器覆盖。

## 新鲜验收

81项连续流程＋41项结算边界＋32项范围／导航，共154项检查通过；0 JS／视频错误，node语法检查通过。覆盖隐藏4路由、大师内8类窗口打开和返回、顶部＋、缺饵、简化补饵购买、375px页签及弹窗；普通／传奇／NEW、单／五／十连、目标奖有无、背景暂停、卡缩鱼篓、不重发、返回下一竿等回归。

V7d源／运行blob一致，第26帧起鱼、660ms连续曲线、落板篮口和上一轮天气修复保持。最终MP4全片解码exit0，根代理抽看起飞／落篓＋1／结算／关闭。单文件复制到独立目录实测渲染，所有已绑定图片加载、无外部资源请求。证据：results.json、boundary-results.json、scope-results.json、standalone-result.json、build-result.json、gui-evidence.json。

本轮真正Claude复核保存于[review-master-only.md](../../claude-review/review-master-only.md)，模型／会话与最终结论看run-master-only.json；Claude审帧和源码，不冒称其播放MP4。没有改Unity、配置或c6原片，没有commit/push／发布；没有本版Performance，不能声称全页60fps或整体实机一致。

## 剩余范围

当前仅大师内13项业务／模板差异，见上方当前表。目标生成／当批刷新／配置鱼币计奖、等级模型、排行榜、礼包状态等仍需对齐；目标刷新＋排行＋竿包及联合回归粗估10–15小时，其他大师内项另排。已隐藏四活动不再纳入收尾估算。存钱罐客户端旧单档与同提交配置三档冲突先核实际包；已批准A图与after结算继续保留。

P2仍有手机批次数量角标小、单条下方留白、局部稀有氛围弱、脱钩后局部涟光至多600ms。用户已接受源竿梢出顶；约0.17秒咬钩→收线是正式选定方案，不列缺口。
'''
(R/'收窄交付.md').write_text(body,encoding='utf-8')
f=P/'README.md';s=f.read_text(encoding='utf-8');s=re.sub(r'> \*\*最新：传说全屏白斜线[^\n]*', '> **当前范围：只展示钓鱼大师。** 已隐藏兑换／战令／每日补给／拼图入口，代码素材保留；[收窄版交付、154项验证和新干净录屏](reports/master-only/收窄交付.md)。大师内排行、礼包、目标、鱼篓、猪、结算保留，天气修复和批准结算保持。',s,count=1);s=s.replace('reports/web-runtime-audit/网页vs实机差异_只读盘点.md','reports/master-only/大师范围差异.md');s=s.replace('排行、礼包、目标刷新、商店/任务等存在已核差异','大师内排行、礼包、目标刷新等仍有13项已核差异；隐藏活动不再计入');s=s.replace('37,464,002字节','37,464,992字节');s=s.replace('| reports/legend-weather-fix/ | 当前天气修复＋已批准结算回归；新干净三竿录像、81+41+13项验证 |','| reports/master-only/ | 当前仅大师范围，154项验证＋新干净三竿＋大师内13项差异 |\n| reports/legend-weather-fix/ | 上一轮天气专项，历史录像仍含旧五活动页签 |');f.write_text(s,encoding='utf-8')
f=P/'交接_01a1ca97_20261112.md';old=f.read_text(encoding='utf-8');(R/'交接_收窄前快照.md').write_text(old,encoding='utf-8');f.write_text(f'''# X3钓鱼网页当前交接 · 仅钓鱼大师

**最新用户15:45范围收窄已实施：只展示钓鱼大师。隐藏鱼币兑换／钓鱼战令／每日补给／钓鱼拼图入口，源码素材留存；大师内排行／礼包／额外目标刷新／鱼篓／猪／结算都保留。** 早先红灯停手指令已由15:40撤销，不能沿旧交接停工或把已完成单重复做。

入口 [index.html](index.html)，{d['html_bytes']:,}字节，SHA `{d['html_sha256']}`。当前唯一入口报告：[reports/master-only/收窄交付.md](reports/master-only/收窄交付.md)。活动源仍revision-v2；MASTER_ONLY=false重建可恢复旧页签，未删页面代码和732项资源。

## 当前完成范围

- 已批准after结算已接普通／传奇／个人首获NEW；背景暂停，350ms关闭缩向篮口；单/五/十连、目标奖有无、不重发均回归。
- 传说白斜线/整体发灰天气已修：局部透明涟光低于UI鱼/篮子，提竿前清空；不是用户批准全屏雨线。
- 正式V7d无鱼拉线35帧24fps；第26帧26/24秒，从源(755,392)出本竿实际图鉴鱼，660ms连续曲线，入口150ms、片尾自带淡出后不再加溶解。无新生成，无需等c6新片。
- 落板鱼篓地面(474,1000)，182×169、1.3倍，篮口(474,924.7421875)，飞鱼/+N/弹跳同锚。A渔夫猪/底座已接，未用废弃B。
- 顶部＋及缺饵留在大师补饵弹窗，不再开每日补给；仅修归属，现有50/100数据仍简化，D04待原生对齐。
- 保留X3摆钩；咬钩→收线约0.17秒短溶解是用户正式定稿，不列临时或缺口。

## 最新干净录像

`{d['video']}`

42.24秒720×1280/25fps，普通2＋传奇1连续，无说明/GM/同步点；正式网页GM保留。旧legend-weather-fixed与harvest-approved录像仍有旧页签，只作历史，勿混时间。

{table}
154项新鲜检查、GUI记录、构建日志、真实Claude独立复核均挂当前交付报告。Claude只读帧/源码，根代理全片解码与阶段抽帧；无Performance新结论，不报整页60fps。单HTML隔离复制后可渲染且无外部资源请求。

## 下一批只做大师范围

13项[当前网页vs实机差异](reports/master-only/大师范围差异.md)：D01排行、D02鱼竿礼包、D03成就礼包、D04补饵礼包、D05–D07目标生成/当批刷新/奖励、D08等级、D13鱼篓弹窗、D14图鉴重量纪录、D15升级/世界纪录等扩展结算、D16猪规则版本冲突、D17大师时间状态。每项网页/基线/证据/估时已列，不再列隐藏四活动为待完成。

优先统一目标/等级/积分→排行→鱼竿礼包。目标刷新＋排行＋竿包和联合回归粗估10–15小时，其他大师项另排；旧3–5小时全包估算撤回。此次只是隐藏入口和盘点，没有实施这些业务对齐。指定真源f6c7136e730eebc837eb6152f41d4e798a064cd2；31份代码配置＋4个prefab原证据保留在reports/web-runtime-audit/audit-evidence.json。当前设备包/像素/日切仍实机未核，猪旧客户端单档与同提交配置三档冲突不能按印象选边；A图/after卡不推翻。

下一步性能复测、375px小角标/单条留白、独立抛竿连续片仍可作为大师体验后续项；已隐藏的兑换、战令、每日补给任务、拼图不算本窗口剩余。当前无Unity/配置/c6原片改动，无commit/push或发布。
''',encoding='utf-8');print('Updated current report, handoff and README to Master-only scope')
