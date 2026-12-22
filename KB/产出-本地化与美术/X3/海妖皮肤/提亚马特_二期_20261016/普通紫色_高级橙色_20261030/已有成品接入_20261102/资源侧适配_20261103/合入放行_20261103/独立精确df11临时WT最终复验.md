{
  "task": "干净df11临时工作树精确导表验收",
  "type": "config",
  "checks": [
    {"rule":"精确HEAD与状态","level":"block","passed":true,"detail":"临时WT detached于4a4773cda15afb5c4947e856bc80015a2756b3a0，当前干净且保留。"},
    {"rule":"官方执行入口","level":"block","passed":true,"detail":"wrapper、cwd、X3_CLIENT_ROOT和日志InputPath均指指定临时WT，输出独立定向D盘。"},
    {"rule":"退出与错误","level":"block","passed":true,"detail":"15:27:47结束，exit0；独立扫描日志ERROR=0。"},
    {"rule":"完成签名与产物","level":"block","passed":true,"detail":"protoc/localization/MD5三签名齐，生成556个配置bytes。"},
    {"rule":"关键二进制一致","level":"block","passed":true,"detail":"MechaSkin、ActvScoreGroup、RankCfg、Reward与上一轮已独立反解产物逐字节相同。"},
    {"rule":"白名单一致","level":"block","passed":true,"detail":"仅生成CRLF与源LF差异；换行归一后全文相同，源文件未覆盖。"},
    {"rule":"告警与证明准确","level":"warn","passed":true,"detail":"实际343条告警：342条unused import，另1条会所素材检查跳过。D盘及KB副本已修正并一致，跳过项未冒称通过。"}
  ],
  "summary": "7/7 客观项通过。本地官方全量导表exit0、无错误验收通过。",
  "blocking_failures": [],
  "human_review": [
    "会所素材检查因稀疏WT被跳过，不代表该素材校验通过。",
    "临时WT保留不删；未查询、触发或等待CI，未重验GUI。",
    "未修改业务文件或marker；已持久化handoff，主窗可按本轮范围收口。"
  ]
}

CHECK_DONE type=config passed=7/7 blockers=0
