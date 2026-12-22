# 建立验收方案和判读结果

在解压后的 character-qa 目录运行 PowerShell 示例。替换候选路径，工作目录用新目录。Python 3.10+，脚本只用标准库。模板和检测脚本不会改动模型。

```powershell
$skill = '.'
$work = Join-Path ([IO.Path]::GetTempPath()) ("character-qa-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $work | Out-Null
Copy-Item "$skill/assets/plan.json" "$work/plan.json"
```

## 固定范围

在副本中填写 scope，注明验收目标、参考和基线版本、相机与单位、采样矩阵、允许接触组、引擎及预算来源。把各维度拆成可单独复测的行。每个适用维度至少一项。对范围外的维度用 `{"na":"仅验静态头像，无服装交付"}` 替代整个数组。缺输入、没测或当前工具不支持的适用项保留空结果。

每项用全局唯一 id，method 写明如何取得真值、计量对象、统计口径与判限依据。op 为 max、min 或 review。数值型必须有 limit 和 unit。指定 baseline 和 tolerance 时还要满足相对已认可基线的退步不超容差。max 表示越小越好，min 反之。建议把均值和最差值分开。

例如，以下单项来自本项目 R4 的特定标尺。复制前重新校准。

```json
{
  "id": "front.half_L.max",
  "method": "ref2 冻结标记的左侧颏宽最大绝对残差，1.5 mm 约为原图两像素",
  "op": "max", "unit": "mm", "limit": 1.5,
  "negative": "只扩大左侧颏部，其他部分不动"
}
```

negative 指定要单独破坏的特征，结果中自动增加 bad。保留正常样本和坏例的不同定位符。要求同一个检测器在正常样本通过，在坏例上按绝对阈值失败。只因超出回归容差、散列变了或其他检查失败均不能证明检出。对只允许人工判断的项目，记录评审依据和最差机位。用户要求本人签收而尚未签收时保留空值。

## 建立记录并测量

```powershell
$asset = './character.glb'
python -B -X utf8 "$skill/scripts/qa.py" prepare "$work/plan.json" $asset "$work/run.json"
python -B -X utf8 "$skill/scripts/glb_geometry.py" $asset > "$work/geometry.json"
```

prepare 绑定方案和候选字节，不覆盖已有 run。多文件交付可用逐文件 SHA-256 清单作为候选，评审者另行核实实际文件与清单一致。新版本使用新 run。保留冻结方案的独立副本和散列，禁止在当前 run 内更新散列来追认放宽后的门槛。

glb_geometry 适用于单一内嵌缓冲、非压缩、稠密 float32 POSITION、三角列表 GLB 2.0 和同结构 VRM。只检查绑定姿态，按图元统计非有限坐标顶点、越界三角形和严格零面积三角形。内存中改一个正常面的索引，复用原检测器并推算替换后的异常总数。退出 0 表示该子集通过，1 表示发现错误或控制失败，2 表示不支持或无法解析。不要据此认定拓扑、蒙皮或格式完整通过。

将 geometry.json 的 candidate_sha256 与 run 对齐。把 value 和 negative.value 分别写到 invalid_geometry 及其 bad.value。若无有效负样本，留空并核对原因。其余各项调用项目检测器或按表实测，保存日志、叠图、原始片段或审查记录。

run.json 的 results 以检查 ID 为键，单项记录示例如下。数字来自 R4 的既有回执，路径相对于 run.json，也可使用绝对路径。证据形式为非空文件路径加 # 和可复核的行、字段、角度或时间。

```json
{
  "value": 0.549908855959,
  "note": "最差在原图第 522 行，左颏边界可见",
  "evidence": "negative.json#R4.cases.wide_left_only.before_mm",
  "bad": {
    "value": 7.68896105698,
    "evidence": "negative.json#R4.cases.wide_left_only.after_mm"
  }
}
```

review 的 value 填小写 pass 或 fail，未知留 null。对 review 坏例填 fail 表示评审识别出缺陷。把失败项的复现步骤和反例补进缺陷卡。所有数值用计划指定的单位。

## 判读

```powershell
python -B -X utf8 "$skill/scripts/qa.py" check "$work/plan.json" "$work/run.json" > "$work/report.json"
$LASTEXITCODE
```

- 0 PASS 表示声明范围内所有已列要求满足，报告仍需列出不适用范围和人工观察。
- 1 FAIL 表示存在失败或坏例漏检，同时查看其他项的缺证据情况。漏检意味着检测器不能支持放行，单凭漏检不能断言候选损坏。
- 2 REVIEW 表示缺测量、定位、证据、评审或负样本，当前无法确认。
- 3 INVALID 表示方案、输入或散列错误。查清候选与方案是否匹配，再建立新记录。

脚本复算阈值并检查证据文件存在且非空。它不解析任意证据的内容、不验证定位符语义或评审者身份，也不判断方案有无漏项。复核时抽查原始数据、分母、最差帧和坏例，发现矛盾就撤回相应通过判断。
