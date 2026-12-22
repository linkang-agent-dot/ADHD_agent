from pathlib import Path
import json,hashlib,subprocess
R=Path(__file__).parent;P=R.parents[1];d=json.loads((R/'results.json').read_text(encoding='utf-8'));sha=hashlib.sha256((P/'index.html').read_bytes()).hexdigest();assert d['html_sha256']==sha
complete=next(e for e in d['x3_events']if e['view']=='targets-complete');refreshed=next(e for e in d['x3_events']if e['view']=='targets-refreshed'and e['t']>=complete['t']);before=next(e for e in d['subviews']if e['view']=='target-before');after=next(e for e in d['subviews']if e['view']=='target-after');lines=(P/'revision-v2/x3_views.js').read_text(encoding='utf-8').splitlines();refs={name:next(i for i,l in enumerate(lines,1)if l.lstrip().startswith(name+'('))for name in ['rollTargets','settleTargets','targetArt']}
msg=f'''16:12目标不刷新单已由当前交付覆盖，本次只核对既有真源与证据，没有重复改代码/加测第5项。当前HTML SHA {sha}，与最新连续录屏results.json一致。
规则真源固定f6c7136e730：
1) 何时刷新：gdconfig/tsv/ActvFishingGameOrderRule__ActvFishingGameOrderRule.tsv:30，ID24 TARGET_REFRESH MatchCount=1；server/GameServer.Hotfix/PlayerMeta/Activity/FishingGame/FishingGameRules.cs:133–137说明模式1集齐立即换组。Catch.cs:198–224逐鱼处理，第三种命中后同批立即RollTargets，不等下一竿/每日；剩余鱼继续算新组。
2) 抽取池：FishingGameRules.cs:184–209；先按轮档权重100/50/10，再按该档品质权重，从当前渔场且经验已解锁鱼里抽3种不重复。TSV:7–12为权重行。新组可能含上一组鱼种，不强制“每组不同”，但旧命中勾清掉。
3) 发奖：Catch.cs:209/215/218，当前轮每种首次命中发命中奖，集齐发完成奖，重复同鱼不重复奖；按轮档和这条鱼结算前等级选行（FishingGameRules.cs:126–136）。当前配置发鱼币；TSV:31 TARGET_SCORE=1，同额计榜。示例本片1级低档最后一种命中11币+集齐34币，合计45，非固定3饵。
4) 刷新表现：client/Assets/Scripts/UI/Actv/FishingGame/UIActivityFishGame.cs:371–380按ACK的orderFishIds/targetHitFishIds重新Bind；FishingGameCardWidget.cs:30–50直接绑定鱼图、Cover/Check开关。已查代码无显式全勾停留/换组Tween；prefab是否有内置动效和具体时长仍标“实机未核”，不自定。网页同槽更新三卡，清旧勾；批次余鱼命中时可有新组勾，不人为等下一竿。
网页实现：revision-v2/x3_views.js rollTargets:{refs['rollTargets']}、settleTargets:{refs['settleTargets']}、targetArt:{refs['targetArt']}。现有x3-checks.json已覆盖当批两轮完成/余鱼进新组、同轮重复只奖一次、鱼币入包并计总日榜、100轮目标均来自解锁池且不重复。
干净MP4：{d['video']}。{before['video_seconds']:.3f}s为集满前（两勾）；{complete['video_seconds']:.3f}s第三种命中并完成，{refreshed['video_seconds']:.3f}s逻辑已换组；{after['video_seconds']:.3f}s关完结算/世界纪录/升级后新目标组清楚可见。中间是弹窗遮挡，不是延迟到71秒才刷新。前后图reports/x3-subviews/record-target-before.png / record-target-after.png。GUI已通过，最新整份网页此前已交给leader带登录发布。
这是一条补发历史单；当前不重开实现、不重录、不追加第5项。'''
(R/'额外目标刷新_规则与既有验收.md').write_text(msg,encoding='utf-8');p=subprocess.run(['python','-X','utf8','C:/ADHD_agent/CodexDispatch/dispatch.py','report','--session','01a1ca97-f558-7391-a3b5-ec94c04db9cf','--status','完成','--msg',msg],capture_output=True,text=True,encoding='utf-8');print(p.stdout,p.stderr);raise SystemExit(p.returncode)
