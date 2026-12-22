from pathlib import Path
import subprocess,sys,json,hashlib
R=Path(__file__).parent;P=R.parents[1];d=json.loads((R/'delivery-summary.json').read_text(encoding='utf-8'));assert hashlib.sha256((P/'index.html').read_bytes()).hexdigest()==d['html_sha256']
def report(msg):
 p=subprocess.run([sys.executable,'-X','utf8','C:/ADHD_agent/CodexDispatch/dispatch.py','report','--session','01a1ca97-f558-7391-a3b5-ec94c04db9cf','--status','完成','--msg',msg],capture_output=True,text=True,encoding='utf-8');print(p.stdout,p.stderr,flush=True);assert p.returncode==0
report('15:40四项已按序收口：批准after结算普通/传奇/首获NEW新回归通过（背景暂停、主卡缩篓、单/五/十连及目标奖有无）；P01白斜线/整景发灰已同帧A/B定位并修复，提竿前清天气、鱼和+1可见；135项验证及GUI check/complete通过。真正Claude Opus5.5会话5edabfe0-1db3-4804-968e-2d988d3a6abf无P0/P1（只审帧/源码，根代理全片解码+阶段自看）。\n新干净连续普通2＋传奇1MP4：'+d['video']+'，38.48秒720×1280/25fps，无右说明/GM/同步点。\n'+(R/'timestamps.md').read_text(encoding='utf-8')+'\n当前网页 '+str(P/'index.html')+'；证据/剩余清单 '+str(R/'交付与剩余清单.md')+'；交接已更新，不再停在旧红灯指令。未改Unity/配置/c6原片，无commit/push/发布。17项业务实机差异仍未实施，不能写整页已对齐或60fps。')
report('剩余清单直接回报（已完成仅下列具体范围，整页未实机对齐）：\n'+(R/'remaining-table.md').read_text(encoding='utf-8')+'\n目标刷新＋排行榜＋鱼竿礼包及联合回归粗估10–15小时，等级模型/其它页面另排；旧3–5小时全包估算已撤回。共享项不机械累加；这是只读估时，不是已经开工修上述业务。')
s=(P/'reports/web-runtime-audit/网页vs实机差异_只读盘点.md').read_text(encoding='utf-8');table=s[s.index('| ID／项'):s.index('## 不能误修')]
report('网页 vs 实机差异直接回报：真源指定f6c7136e730eebc837eb6152f41d4e798a064cd2的客户端/模板/TSV，31份代码配置＋4份prefab；不是当前脏工作树。表内W为天气修复前审计快照，新增天气helper后当前后续行号+2；本轮仅天气改动，以下17项未实施对齐。当前运行包/逐像素表现实机未核。\n'+table+'\n完整证据及原路径索引：'+str(P/'reports/web-runtime-audit/网页vs实机差异_只读盘点.md')+'；audit-evidence.json同目录。建议下一批目标/等级/积分→排行榜→鱼竿礼包。用户批准after卡与A猪保留，存钱罐客户端单档/配置三档冲突先核实际包，不能按印象选边。')
