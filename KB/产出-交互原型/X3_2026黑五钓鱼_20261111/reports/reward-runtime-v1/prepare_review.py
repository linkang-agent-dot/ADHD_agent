from pathlib import Path
from playwright.sync_api import sync_playwright
import json
P=Path(r'C:\ADHD_agent\KB\产出-交互原型\X3_2026黑五钓鱼_20261111');R=P/'reports'/'reward-runtime-v1';sample=json.loads((P/'reports'/'reward-static-v1'/'proposal.json').read_text(encoding='utf-8'))['sample'];sample['newIds']=[];sample['targetBonus']=sample.pop('target_bait');sample.pop('main_new_flag');sample.pop('new_variant_only')
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome',headless=True);p=b.new_page(viewport={'width':720,'height':1280});p.goto((P/'index.html').as_uri());p.wait_for_function("document.body.classList.contains('ready')");p.add_style_tag(content='#gmBar,#toolsToggle,#tools{display:none!important}');p.evaluate('fit()');p.evaluate("r=>{result=r;setPhase('result');showReward()}",sample);p.wait_for_function("fishingPrototype.harvest().modal==='reward'");p.wait_for_timeout(400);p.screenshot(path=str(R/'approved-sample-runtime.png'));b.close()
prompt=f'''请用真正Claude做本案用户要求的独立只读验收，不控制电脑、不写文件、不生成素材。
目标：用户17:15已确认after.png“钓鱼这个OK的，感觉到位”，要求接入普通、传奇、首获NEW；录普通2竿+传奇1竿干净连续流程。不能把已批准布局重新改风格。
案例根{P}，本轮证据{R}。
请读取：reports/reward-static-v1/after.png、after-new.png、proposal.json（已批准的静态模板）；本轮approved-sample-runtime.png（仅渲染同数据用于视觉对照，不当真实交易）、cast1-reward.png、cast2-reward.png、cast3-reward.png、boundary-x10.png、mobile-ten.png、final-flow-contact.jpg、delivery-summary.json；results.json/ boundary-results.json按需关键段。
活跃源revision-v2/reward.js、reward_modules.py（完整原生卡/ItemUnitView框/木托盘，非新生图）、native.js的settle/resetScene/closeOverlay/planCatch/prepareFishingFrames，native.css末尾harvest规则。禁止打开37MB内嵌index。
实现：静态850×1198设计等比720/850，top38；保持60%压暗和背景世界鱼篓坐标；主卡先入280ms、其余组显现；结果背景就绪后暂停；close350ms缩到实时投影篮口、其余淡出并恢复待机；关闭不再发奖。单条隐藏重复批次托盘，单奖励居中；多条按鱼ID合并数字，目标鱼饵只在真实目标完成显示；NEW仅主鱼属于newIds；普通/传奇共用已批准样式。
证据：最新真实流程63断言，另41边界断言，0 JS/video错误。第一普通NEW、第二普通复获无NEW、第三传奇NEW。录屏开始前预置图鉴把第二普通设已收集，第一普通未收集；三次结算均由本地真实钓获产生。边界10/5/1连实际通过skip入口结算；重复十条显示10、延迟渲染时reset不重开弹窗为专门构造的测试。
干净MP4已生成38.36秒720×1280/25fps，无右说明/GM/同步点（GM仅录屏上下文隐藏）。时间点见summary，奖励shown 10.461/23.126/34.665，动画稳定约+0.31s。末尾V7d35帧24fps与UI动画分开，不宣称全页60fps。
重点：是否保持已批准视觉层级、普通与传奇/NEW条件正确，真实奖励值无硬编码328/3/10、背景冻结与多竿恢复、关闭重复输入与取消保护、手机边界、篮子/猪入口留存。对照最终连续接触表的shown和close时间与画面是否一致。给出P0/P1、剩余P2及判据，别把已接受竿梢出顶列阻塞。不为静态对照样例声称Unity已接入或该页整体用户定稿。'''
(P/'claude-review'/'request-reward-runtime-v1.md').write_text(prompt,encoding='utf-8');print('Ready independent Claude review')
