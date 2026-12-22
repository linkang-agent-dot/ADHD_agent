from pathlib import Path
import json,hashlib,datetime
p=Path(r'C:\ADHD_agent\KB\_自动流水\客服单\CS-306118');r=Path(r'C:\ADHD_agent\CodexDispatch\reports\01a1f6d3-5c1b-72c0-b811-cdb8816e50ed.md')
text='''
## CS-306118最终回报｜主交付为玩家选择表

UUID：01a1f6d3-5c1b-72c0-b811-cdb8816e50ed。

受众关心：给玩家一份可直接回复“编号×次数”的英语道具价格选择表，客服据历史余额审核。

### 已交付（无代码提交）

- 玩家ShipsAhoy，UID1022870，1620服（#63），goldus3，英语。
- 回收前1682张高级兑换券（1218）＋120枚弹珠币（1215）；目前最新数仓快照两余额0。已折合领取34240冒险阅历＝1682×20＋120×5。
- A项周年庆典永久岛屿1250张，按历史余额可覆盖1件、余432。高级A-L12项、普通M-U9项均列官方名称、价格、数量／次数及填写栏；普通币选择预算120+50×L换币次数，明确不能叠加各项最高值。
- 用户本窗最新纠正“你要列出来让他选”已落实：玩家选择优先、岛屿A置顶、直接回复编号示例；长篇核查Reference仅补充。
- 主交付英语：C:/ADHD_agent/KB/_自动流水/客服单/CS-306118/CS-306118_English.html（同名.md）。
- 中文对照：C:/ADHD_agent/KB/_自动流水/客服单/CS-306118/CS-306118_中文对照.html（同名.md）。
- 接管入口：C:/ADHD_agent/KB/_自动流水/客服单/CS-306118/README.md。

### 新鲜验证与证据

- 只读Jira完整issue/7评论：evidence/jira_issue.json；玩家原截图evidence/player_original_image.png，英文回收邮件显示34240且已领取。
- iGame GET /ark/game_info/1022870/basic?serverId=1620，production webgw-cn，gameid1090：evidence/igame_basic.json，姓名/服/语言核准。
- TRINO_HF查询SQL：evidence/currency_history.sql、recycle_credit.sql、latest_snapshot.sql、activity_window.sql；各有同名.json回执。余额快照ETL北京时间2026-11-20 10:21:06.340；不是秒级在线背包直读。
- 关键查询：v1090.ods_user_asset按user_id='1022870'及Item_1215/1218/1214/1217、partition_date>='2026-10-30'取385行；回收子ID101042；v1090.dl_active_user_asset_balance_d当日两资产balance0。
- AO101042→Content8511/Shop172→1721普通11档/1722高级16档，不是ActvExchange。当前master8a331b2530679805b5adcda7bb2917ffc7672f52与历史master2d03ca2513221cc684ce009d3f5f4ef588ed0076的本期货架一致。官方Text全部名称已核。
- evidence/document_validation.json：来源、行数、历史购买限购扣除、数学与8份文档SHA。evidence/independent_check.json：8/8 PASS、0 blocker（本案业务验收，未硬套GSheet设计清单）。
- evidence/render/render_validation.json：两主HTML各最终路径／隔离复制／700px渲染通过，当前SHA对应、0错误、0外链；已目视英语及中文截图。截图同目录*_top.png、*_section_*.png。

### 已改未验／未决

- 无文档待验项。原始英文客服聊天逐字稿未取得；永久外观当前拥有资格未查；内部README已披露，玩家稿保留客服审核条件。

### 没做

未发奖／补偿、未回收已领冒险阅历、未改玩家数据、未回复或修改Jira、未对外发送；未改配置仓／Unity、无commit/MR。选择表交leader审阅，是否特殊处理由用户／客服决定。
'''
with r.open('a',encoding='utf-8') as f:f.write(text)
v=json.loads((p/'evidence/render/render_validation.json').read_text(encoding='utf-8'));assert all(hashlib.sha256(Path(x['file']).read_bytes()).hexdigest()==x['html_sha256'] for x in v)
receipt={'at':datetime.datetime.now().astimezone().isoformat(),'report':str(r),'report_bytes':r.stat().st_size,'primary_html_hash_matches_render':True,'independent_check':'PASS 8/8','visual_review':'English top/premium/normal and Chinese top/normal screenshots inspected; no clipping or missing glyphs observed.'}
(p/'evidence/final_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(receipt,ensure_ascii=False))
