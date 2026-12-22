请真实Claude只读复核本轮“拉杆/提竿甩鱼缺口与预留接口”，不运行、不写文件、不操作Unity/桌面。
项目C:/ADHD_agent/KB/产出-交互原型/X3_2026黑五钓鱼_20261111。用户说html缺拉杆动画，leader明确：素材c6生成，Codex不能生成，素材前先留收线→拉杆→入篓段，短溶解用户已定。
现状证据reports/rod-lift-slot/before-runtime.json和before-catch.png：收线成功catch/basket仍active=reel，500ms后飞sprite，没有人物提竿，非定格/非切待机。竞品contacts首竿7.1–8.1s、次竿15.1–16.0s，逐0.15s样本估0.9–1s（非逐帧精确）。
改动：revision-v2/motion-slots.json lift.enabled=false，预期文件名AminaSternRodLiftV1.mp4仅接口约定，假设1500ms但实际用ended，170ms溶解。motion-approved需leader给实际path+approval再开启。native.js motion.prepare lift不循环、show支持可取消溶解，playRodLift按ended再溶解idle入篓，有missing500ms原回退、pendingCatch/phase保护、reset取消等待。build_v2.py/app_v2.html注入SLOTS，仍单文件内嵌。
请重点查P0/P1：取消/重置异步串竿、多视频重叠、首帧seek就绪、无限等待、旧素材缺失不会加假停顿、收线/跳过/脱钩边界，指出具体文件行号。reports/rod-lift-slot/verify_lift.py和results.json（若尚未完成可稍后读）区分正式disabled页面和内存注入V7c作替身的接口测试，不可说已有真实拉杆片。替身只测接口不证明实际演出衔接。c6实际尾帧/鱼接点尚未知，接片后仍需量接点与真实连续录屏验收。
这次不改储蓄罐/鱼篓/稀有演出视觉，不把已定稿短溶解判未达标。简洁给结论+P0/P1/P2。