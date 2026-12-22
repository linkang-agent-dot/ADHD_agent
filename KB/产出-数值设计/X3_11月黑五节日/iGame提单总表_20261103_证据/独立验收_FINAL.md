{
  "task": "黑五iGame提单总表独立复查",
  "type": "config",
  "conclusion": "最终修订版盘点表通过；原日期不确定性丢失问题已修正。此结论仅确认盘点准确，不代表可以直接submit或已经部署。",
  "checks": [
    {"rule":"分支正确／固定源","level":"block","passed":true,"detail":"按指定df11提交8914a697cac980b4e65ebb2b104e90cf43f6e044读取；8张证据源表SHA256全部匹配，未用工作树feature HEAD替代。"},
    {"rule":"明确黑五AO无漏项","level":"block","passed":true,"detail":"源表772个AO中，组168/173共37个，加组外106111/106112为39个；盘点集合完全一致。"},
    {"rule":"钓鱼候选依据","level":"block","passed":true,"detail":"独立核实103016→ActvPack3012→800055～800059→Reward40529→9201070鱼饵→FishingGameCfg21219100；4个钓鱼AO存在，正文保留3749归属及开法待张力确认。"},
    {"rule":"引用ID存在","level":"block","passed":true,"detail":"43个AO按各自ActvType核对对应Content表，全部存在；18条Schedule两端AO亦全部存在。"},
    {"rule":"MailID必填","level":"block","passed":true,"detail":"43个候选AO的MailID均为101109，无空值或0。"},
    {"rule":"自动子活动链完整","level":"block","passed":true,"detail":"源配置18行与证据完全一致，均IsOn=1、StartTime=0、DurationType=2；对应15个唯一子AO，103911由四期航海分别绑定。"},
    {"rule":"独立主单分类","level":"block","passed":true,"detail":"39个明确AO拆为24个独立主单候选和15个子AO，无交集、无遗漏；未将24误称最终单数。"},
    {"rule":"BP及集市不误判自动开启","level":"block","passed":true,"detail":"四个航海BP、福箱BP102267及福箱集市101357均无上述Schedule绑定，主表已要求单独处理。扇出源码及SHA匹配，正文保留Master.IsGlobal和生产代码/实例类型未验边界。"},
    {"rule":"日期计算正确","level":"block","passed":true,"detail":"D0=2026-11-13，D20=12-03；全部可计算日期一致。航海四期为11-13～17、11-18～22、11-23～27、11-28～12-03，连续5/5/5/6天。"},
    {"rule":"日期不确定性可见","level":"block","passed":true,"detail":"修订版43条Markdown与结构化JSON逐字段一致；100652、103912、101357的推导/待确认已显示独立列。106113保持未定，三项#10促销锚点及福箱P2未冒充定稿。"},
    {"rule":"门头时间风险有真链","level":"block","passed":true,"detail":"Visit5610.PackID=211173；三个黑金名品大厦FurnitureSkin均关联Pack211173、ShowTime1519。TC1519结束于2026-11-26 23:59:59 UTC，确与3765顺延后11-27起的计划冲突，正文明确不能只改iGame单解决。"},
    {"rule":"缺AO模块如实列未知","level":"block","passed":true,"detail":"省省卡、公会累充、服务器礼包、特惠、每日P3、老虎机/券、皮肤直购等未定位模块未借用旧AO或990xxxx夹具补空。"},
    {"rule":"生产列表覆盖完整","level":"block","passed":true,"detail":"四页response.success均为true，条数300/300/300/51，总数951；951个唯一record，gameId全部1090。"},
    {"rule":"生产匹配及查询边界","level":"block","passed":true,"detail":"独立重算43个AO及指定黑五名称/备注关键词，匹配0。正文限定为该时点可见生产列表；草稿、DEV及服组/schema明确未查，未宣称后台全域无单。"},
    {"rule":"同名配置排除正确","level":"warn","passed":true,"detail":"109003～109006源注释为常规AC战场；150301未确认归属3753，均未计入39个明确黑五AO。"}
  ],
  "summary": "15/15 客观项通过",
  "blocking_failures": [],
  "resolved_findings": [
    "原主表遗漏date_basis，导致部分推导日期看似已定；主代理新增可见列后已独立复核通过。"
  ],
  "human_review": [
    "正式提单前确认精确时分秒、服务器范围、schema及跨服分组；24个主AO候选不是最终单数。",
    "张力确认4个钓鱼AO是否为本期正式配置及其联动开法。",
    "确认生产代码和主活动实例满足自动扇出条件，避免对子AO重复手工开单；四个航海BP仍需单独处理。",
    "3733钥匙售卖晚于已确认消费计划、3765展示TC未顺延，两项业务风险仍未解决。",
    "确认100652及配套窗口、106113日期、三项#10促销锚点、福箱P2，以及未定位模块的正式AO。",
    "草稿、DEV及后续新增生产记录未覆盖，正式部署前需重新回读。"
  ],
  "not_applicable": [
    "本次未修改TSV，不涉及Reward行连续性、新发奖价值对账、新增ID段或导表夹带验收。",
    "未提供GSheet；不执行三层同步比对。X3引用按指定提交逐表核验，未调用P2专用GSheet映射。"
  ],
  "actual_changes": "验收员未修改产物、配置、代码或共享状态；仅执行要求的持久化handoff。",
  "verification": "独立核对固定提交、43条主表、自动链、鱼饵链、日期算式、门头引用及四页已保存生产响应；未新调用API、认证、Bridge、Unity或GM。",
  "artifact_sha256": {
    "document": "95bdb5e78ed214caa926a3980413c8e353915854e8895391feeb67d1136d6752",
    "structured_evidence": "0b8b12d6fbfe232831e888535134b583bdac100807f3fe08a275baf1dfa46ead"
  },
  "unresolved": "以上业务确认、运行条件及正式部署验证仍待处理。",
  "next_step": "主对话落盘回执并转交待定项；可交付此盘点表，不得据此宣称已部署或直接提交活动。",
  "handoff": "C:\\ADHD_agent\\CodexMemory\\handoffs\\2026-10-29_继续claude里面的思考我们节日12月、1月规划_35499d88\\sub-agent\\task-checker_b9b38337\\checkpoints.md"
}
CHECK_DONE type=config passed=15/15 blockers=0
