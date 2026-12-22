{
  "task": "黑五每日P3通用版WIP配置MR验收",
  "type": "config",
  "conclusion": "6项指定WIP核查通过，未发现本批结构或改动隔离阻塞，可作为待审WIP MR交付；价值对账未通过，不能据此合入或宣称正式数值、实机、部署通过。",
  "checks": [
    {
      "rule": "新链与实际源及bytes一致",
      "level": "block",
      "passed": true,
      "detail": "实际TSV链103017→3013→800060～800064→40530/40630存在；独立读取本次实际bytes，四表目标行与B_导出bytes反解.json完全一致。6个输入文件SHA256均与导表对账报告一致。activity-check为P2 QA表流程，本次X3链由本地真源及实际bytes核对。"
    },
    {
      "rule": "价格数量与WIP口径",
      "level": "block",
      "passed": true,
      "detail": "PackPrice105为499美分、Points50；五包BuyCount均1、Tag均空。实际P1与P3奖励数量逐行保持10/20/2500/25及终奖100，仅1242换52003。文档明确20/100是机械数量克隆，5包$24.95共200信物，不代表等值或ROI通过。"
    },
    {
      "rule": "累充名单仅追加本批ID",
      "level": "block",
      "passed": true,
      "detail": "相对8914a697，100652～100656仅RechargePointPackWhitelist变化；每行严格为原列表追加800060～800064，既有P2漏项未补改。"
    },
    {
      "rule": "四分支空洞建号及原行保护",
      "level": "block",
      "passed": true,
      "detail": "直接读取本地origin/dev、dev_festival、dev_festival_11、qa，目标AO、ActvPack、Pack、Reward行及奖励组均无占用。Reward行16121040～44位于既有最大ID以下，非max+1。四张业务表无删除，原行仅五条累充名单变化。"
    },
    {
      "rule": "TC0登记及代码隔离",
      "level": "block",
      "passed": true,
      "detail": "PostProcessData.py仅在ID白名单增加103017并同步注释，未扩大类型白名单。基线差异仅5个TSV和该Python文件，没有C#、Prefab改动。"
    },
    {
      "rule": "本地官方全导及跳过披露",
      "level": "block",
      "passed": true,
      "detail": "核对run_official_export.py调用官方ExportTable.export_tables，输入为本人WT的tsv；exit.json为0。ExportTable.log无错误，343警告=342 unused import+1会所素材检查跳过；556配置bytes另有16个i18n bytes。文档已披露跳过，没有当作素材通过。"
    },
    {
      "rule": "分支正确",
      "level": "block",
      "passed": true,
      "detail": "实际git branch --show-current为feature/bf-daily-p3-generic-20261103，与预期一致。"
    },
    {
      "rule": "Reward表seq连续",
      "level": "block",
      "passed": true,
      "detail": "X3此表无seq字段，该子要求不适用；新奖励组实际bytes成员分别为16121040～43及16121044，五行DropPara均10000且非空。"
    },
    {
      "rule": "MailID必填",
      "level": "block",
      "passed": true,
      "detail": "新AO103017及五条修改的累充AO，MailID均为101109。"
    },
    {
      "rule": "价值对账",
      "level": "block",
      "passed": false,
      "detail": "cannot_verify：52003独立单价、奖励折钻及总敞口未核；源数量一致不能证明价值合理。此项阻塞正式数值及合入放行，保留于WIP待审说明。"
    }
  ],
  "summary": "9/10 客观项通过；指定6项WIP核查6/6通过",
  "blocking_failures": ["价值对账", "cannot_verify"],
  "wip_structure_blockers": [],
  "human_review": [
    "MR必须保持WIP、不合；先审52003每包20及终奖100的数量与价值。",
    "实际购买、买齐终奖、重登防重未验。",
    "会所素材检查跳过，需另行核验。",
    "实际排期、iGame部署及运行效果未验。"
  ],
  "scope_notes": "X3 TSV为真源。未提供设计GSheet，未核远端push，三层一致不作通过声明；未接Unity、CI或iGame。",
  "actual_changes": "验收员未修改业务文件或marker；仅完成规定持久handoff。",
  "handoff_path": "C:\\ADHD_agent\\CodexMemory\\handoffs\\2026-11-02_读_C__ADHD_agent_CodexDispatch_drafts_20261_12649e72\\sub-agent\\task-checker_49b4814b",
  "parent_next_step": "按已授权范围提交待审WIP MR，原样列明价值阻塞及运行保留项，不合入。"
}
CHECK_DONE type=config passed=9/10 blockers=2
