from pathlib import Path
import json,subprocess,hashlib
R=Path(__file__).parent;P=R.parents[1];d=json.loads((R/'results.json').read_text(encoding='utf-8'));v=json.loads((R/'video-review-data.json').read_text(encoding='utf-8'));sha=hashlib.sha256((P/'index.html').read_bytes()).hexdigest();assert d['html_sha256']==sha;doc=(R/'交付与剩余清单.md').read_text(encoding='utf-8');table=doc.split('## 剩余清单',1)[1].split('已隐藏四活动',1)[0].strip();times=[]
for f in d['flows']:
 flight=next(e['video_seconds']for e in f['basket_events']if e['event']=='flight');land=next(e['video_seconds']for e in f['basket_events']if e['event']=='land');shown=next(e['video_seconds']for e in f['harvest_events']if e['event']=='shown');times.append(f"第{f['cast']}竿 起飞{flight:.3f}/落篓{land:.3f}/结算{shown:.3f}s")
msg=f'''本轮钓鱼大师网页子界面对齐已交付，未改Unity/配置仓/c6视频。入口{P/'index.html'}；SHA {sha}。
真实Claude Opus5.5复审无P0/P1，会话4eb64666-08ba-40e3-8094-6b157f10a18b，报告{P/'claude-review/review-x3-subviews-final.md'}。238项新鲜检查+34状态GUI finish/complete通过；隔离单HTML全部图片/视频加载，无外部资源请求。
最终干净MP4（{v['duration']:.2f}s，720x1280/25fps，无GM/说明/同步点，未拼接钓鱼步骤）：{d['video']}
{'；'.join(times)}。
子页出现时间（秒）：{'; '.join(x['view']+' '+str(x['video_seconds']) for x in d['subviews'])}。
存钱罐按用户已定三档60/120/180，完整129/323/643饵+钻石+VIP奖励、价格/切档/每日限次/买后UTC0清进度全状态已验；旧4903076和反射mock不作目标基准。已修目标当批立即换组/余鱼进入下一组、实际配置鱼币奖和计榜；日榜门槛/排序/结束态、鱼竿三列原生组合包与单买确认/全购互斥、十包成就、八包补饵含10次限购、三列篓/选鱼、统一图鉴纪录和TXT漏键。
隐藏入口：鱼币兑换、钓鱼战令、每日补给、钓鱼拼图。MASTER_ONLY范围守卫保留，源码和素材没有删。批准after结算/V7d/0.17秒定稿溶解/A猪/甲板鱼篓保持。
16张“X3现役同类组件参考 vs 网页”并排及逐页表：{R/'子界面对齐总表.md'}。另有各页改前改后图与猪三档各三状态图。左图明确不是Unity实机截图；图鉴入口资源/比例取f6 BtnBook，锚点仍按V7(500,700)，未将f6整列坐标搬入V7。
网页vs实机差异/剩余表直接回报如下（相同表及所有时间点也在{R/'交付与剩余清单.md'}）：
{table}
唯一冷启动入口与交接已更新：README.md、交接_01a1ca97_20261112.md。规则45002上游文案过时单列待办；未以网页原型声称Unity像素/接服/真付款或整页60fps通过。竞品原片仍在D:/KB_录屏过程稿/产出-交互原型/X3_2026黑五钓鱼_20261111/v3/competitor-original.mp4。'''
(R/'最终回报消息.md').write_text(msg,encoding='utf-8');p=subprocess.run(['python','-X','utf8','C:/ADHD_agent/CodexDispatch/dispatch.py','report','--session','01a1ca97-f558-7391-a3b5-ec94c04db9cf','--status','完成','--msg',msg],capture_output=True,text=True,encoding='utf-8');print(p.stdout,p.stderr);raise SystemExit(p.returncode)
