from pathlib import Path
import json
case=Path(__file__).parent
p=case/'接管入口.md';s=p.read_text(encoding='utf-8')
section='''

## 18:16 最新接管（覆盖上面的旧进度）

- 主仓已受控覆盖 v6 的14个实际差异文件；`overlay-v6-plan.json` / `overlay-v6-receipt.json` 有原像与新SHA。离线`build-v6/command.json` exit0；**唯一Unity正在原生重编/恢复QA**，尚无本轮实机PASS，不能用v4截图证明v6。
- 卡框：用户再次指出紫框内金饰。根因是第二张完整金色卡图充当中性纸层，矩形裁剪仍带原金饰。v6已去掉Parchment图层，专用`FishingHarvestQuality20261112.shader`在单卡本地坐标里保留纸色并统一着色角饰；**四品质实机待验**。不要再仅换Mask宣称解决。
- 选鱼圆底120×130、海螺92×92不动；v6把存钱罐猪缩到92×83使其留在同款圆底内。三档规则文本保留、箭头非循环、主图居中、积分徽标.62倍，之前v4已实验，v6需要新鲜受影响页抽查。
- 图鉴`Auto_UiFishingAtlas.label`从Stack|FullScreen改为None，使主钓鱼场景保持可见。奖励轨道预览和独立详情仍保留；需验背景、首末奖励与返回。
- 右木板原生点击已绑定`ShowTargetColumnRules`，规则从服务器同款OrderRule选取；用已有本地化等级/目标heading及真实鱼名奖励公式，不新增写死中文。
- 鱼饵入口换成福箱同款`UIHeroExchangePack`。Data可选cfg→实例giftID字典；购买按钮用本期真实7707554...实例而非490307x模板ID，既有链式礼包分支不动；需验列表/价/限购/实际绑定，不为纯布局真实购买。
- 第五页拼图已存在：10072111 / 7707554821141954565，Ark根7707554821141954560与main相同，但晚触发startTime。原`ApplyFishingMasterScope`按startTime严格相同过滤，v6改为双方有Ark时比较根ID，否则保留起止时间兜底。无需新部署；已登记RUN/qa.json精确还原清理。
- 新固定水点待机SS及收获→待机SE源片已过源片验收，静音24fps规范后分别替换现有IdleV7、ReturnIdle资产，poster取新SS真实首帧，保留.meta/GUID/DK。`media-v6-receipt.json`有probe和SHA。SurfEffect根移到完整VideoBackground，取消所有阶段随机游走并抵消发射器偏心；需要整段实际录像验静态/收线同点，不能只拿121帧源片追踪报完成。
- **进入收线仍未完成**：Kling任务generate_video_8c86f48e_1794562230运行约30分钟仍后端RemoteProtocolError内部重试；Seedance审核拒绝；Vidu返片有1.5s鱼线大回环、2.5s鱼线断连，已拒绝集成。主仓暂保留旧Enter资源，因此整链路水点和过渡仍不能报通过。严禁混淆返回SE成功与进入SE成功。
- v6释放时AllowAutoRefresh HTTP超时打断finally，已按本轮获取的1个owned锁只Unlock一次，CanReloadAssemblies=True。`editor-v6-recovery.json`留证。后续释放必须嵌套finally保证首个释放失败不吞掉另一个；超时看实际状态，不能盲目重复解锁。
- `wait_resume_v6.py`支持reload期间空HTTP/JSON短暂不可用；它等isCompiling/isUpdating连续3次false后调用RUN/qa_boot.py resume。运行中的最新session需用write_stdin查。`verify_v6.py`准备好了：主入口、4品质presentation_only卡（无网络claim/无到账）、木板说明、鱼饵原生礼包、图鉴、拼图，运行后逐张自己看。**脚本尚未运行/尚未通过。**
- 当前全部修改未提交，MR5532未更新这轮。真正手动钓鱼录屏/奖励只到账一次/持姿态到获取链结束/鲸鱼高级皮肤真实预览仍待验。
'''
if '## 18:16 最新接管' not in s:p.write_text(s+section,encoding='utf-8')
trial=case/'fixed-water-media/local-geometry-v1'
if trial.is_dir():(trial/'REJECTED.md').write_text('Rejected: numeric remap warped the ocean/horizon in root first/mid review. Preserve for diagnosis only; never integrate. No source asset was modified by this trial.\n',encoding='utf-8')
print('handoff updated')
