from pathlib import Path
import subprocess,sys,json,hashlib
R=Path(__file__).parent;P=R.parents[1];d=json.loads((R/'delivery-summary.json').read_text(encoding='utf-8'));assert hashlib.sha256((P/'index.html').read_bytes()).hexdigest()==d['html_sha256']
def send(msg):
 p=subprocess.run([sys.executable,'-X','utf8','C:/ADHD_agent/CodexDispatch/dispatch.py','report','--session','01a1ca97-f558-7391-a3b5-ec94c04db9cf','--status','完成','--msg',msg],capture_output=True,text=True,encoding='utf-8');print(p.stdout,p.stderr,flush=True);assert p.returncode==0
send('15:45网页范围收窄已完成。隐藏了鱼币兑换、钓鱼战令、每日补给、钓鱼拼图4个活动入口；底部仅居中钓鱼大师原生完整按钮，源码和732素材保留，MASTER_ONLY=false重建可恢复。大师内世界/日榜、鱼竿/成就/补饵礼包、目标/刷新、鱼篓/猪/图鉴/结算均保留。顶部+与缺饵留大师补饵弹窗，不漏每日补给；50/100仅本地简化模拟，D04未冒称实机。\n新干净普通2＋传奇1MP4：'+d['video']+'（42.24秒720×1280/25fps，无右说明/GM/同步点）。\n'+(R/'timestamps.md').read_text(encoding='utf-8')+'\n154项新鲜检查、单HTML隔离渲染、GUI check/complete通过。真正Claude Opus5.5会话17e4982f-f325-499d-af8d-5a61fe616611无P0/P1；Claude只审帧/源码，根代理全片解码及抽帧自看。当前网页 '+str(P/'index.html')+'；报告 '+str(R/'收窄交付.md')+'；交接/README已更新。未改Unity/配置/c6原片，无commit/push/发布。剩余P2说明文字提兑换、简化补饵价格/限购等已明列。')
send('当前网页vs实机差异仅钓鱼大师13项，隐藏四活动已移到历史，不再计本窗口待办。冻结真源f6c7136e730的证据保持；当前设备运行包/像素及猪版本冲突实机未核。\n'+(R/'大师范围差异表.md').read_text(encoding='utf-8')+'\n目标/等级/积分→排行→鱼竿礼包为下一批建议；目标刷新＋排行＋竿包及联合回归粗估10–15小时，其他大师内项另排。此轮没有实施这13项业务对齐；无本版Performance，不能报整页60fps。当前有效表 '+str(R/'大师范围差异.md'))
