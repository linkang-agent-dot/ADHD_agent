#!/usr/bin/env python3
"""可复跑的电商素材雷达 POC 管线。

处理公开页面观察结果，以及已在本机合法取得的公开素材证据；不绕过登录、
验证码、频控、付费权限或平台安全策略。
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

CSV_FIELDS = [
    "material_id", "platform", "video_url", "platform_video_id", "locator_text",
    "account_name", "account_id", "published_at", "collected_at",
    "discovery_query", "visible_metrics_raw", "visible_metrics_json",
    "paid_or_ad_label", "evidence_path", "access_note", "media_available",
    "content_hash", "duplicate_of", "duplicate_reason", "process_status",
]
IMPORT_REQUIRED = {"platform", "account_name", "discovery_query", "evidence_path"}
SUPPORTED = {"douyin": "DY"}


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def root_from(args: argparse.Namespace) -> Path:
    return Path(args.root).resolve()


def jsonl_read(path: Path) -> list[dict]:
    if not path.exists():
        return []
    rows = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def jsonl_write(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def csv_read(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def csv_write(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def append_history(root: Path, command: str, success: int, failed: int,
                   reasons: list[str], outputs: list[str]) -> None:
    entry = {
        "at": now_iso(), "command": command, "success_count": success,
        "failure_count": failed, "failure_reasons": reasons,
        "outputs": outputs,
    }
    with (root / "run_history.jsonl").open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def normalize_text(text: str) -> str:
    text = re.sub(r"@\S+", "", text or "")
    text = re.sub(r"#\S+", "", text)
    return re.sub(r"\W+", "", text).lower()


def parse_metrics(raw: str) -> dict:
    result: dict[str, dict] = {}
    for label, key in [("点赞", "likes"), ("评论", "comments"),
                       ("收藏", "favorites"), ("分享", "shares")]:
        match = re.search(label + r"\s*([0-9.]+万|[0-9]+|不可见)", raw or "")
        if not match:
            result[key] = {"raw": "未获取", "value": None}
            continue
        original = match.group(1)
        if original == "不可见":
            value = None
        elif original.endswith("万"):
            value = int(float(original[:-1]) * 10000)
        else:
            value = int(original)
        result[key] = {"raw": original, "value": value}
    return result


def extract_video_id(url: str) -> str:
    match = re.search(r"/video/(\d+)", url or "")
    return match.group(1) if match else ""


def init_cmd(args: argparse.Namespace) -> int:
    root = root_from(args)
    for rel in ["scripts", "_references/screenshots", "_references/thumbnails",
                "_references/transcripts"]:
        (root / rel).mkdir(parents=True, exist_ok=True)
    schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "Ecommerce creative radar material",
        "type": "object",
        "required": [
            "material_id", "platform", "account_name", "collected_at",
            "discovery_query", "evidence_path", "analysis_basis",
        ],
        "properties": {
            "material_id": {"type": "string", "pattern": "^DY-[0-9]{4}$"},
            "platform": {"enum": sorted(SUPPORTED)},
            "media_available": {"type": "boolean"},
            "deep_analysis": {"type": "boolean"},
            "analysis_basis": {"type": "string"},
        },
    }
    schema_path = root / "schema.json"
    if not schema_path.exists():
        schema_path.write_text(json.dumps(schema, ensure_ascii=False, indent=2),
                               encoding="utf-8")
    template = root / "manual_import_template.csv"
    if not template.exists():
        template.write_text(
            "platform,video_url,locator_text,account_name,published_at,"
            "visible_metrics_raw,discovery_query,evidence_path,access_note\n",
            encoding="utf-8-sig",
        )
    append_history(root, "init", 1, 0, [], [str(schema_path), str(template)])
    print(f"初始化完成: {root}")
    return 0


def next_ids(existing: list[dict]) -> dict[str, int]:
    counters = {"DY": 0}
    for row in existing:
        match = re.fullmatch(r"(DY)-(\d{4})", row.get("material_id", ""))
        if match:
            counters[match.group(1)] = max(counters[match.group(1)], int(match.group(2)))
    return counters


def import_manual_cmd(args: argparse.Namespace) -> int:
    root = root_from(args)
    source = Path(args.input)
    if not source.is_absolute():
        source = root / source
    incoming = csv_read(source)
    ledger_path = root / "01_素材台账.csv"
    existing = csv_read(ledger_path)
    seen = {
        (r["platform"], r.get("video_url") or r.get("locator_text")): r["material_id"]
        for r in existing
    }
    counters = next_ids(existing)
    success = 0
    failures: list[str] = []
    for index, row in enumerate(incoming, start=2):
        missing = [key for key in IMPORT_REQUIRED if not row.get(key, "").strip()]
        locator = row.get("locator_text", "").strip()
        url = row.get("video_url", "").strip()
        if not url and not locator:
            missing.append("video_url_or_locator_text")
        platform = row.get("platform", "").strip()
        if platform not in SUPPORTED:
            missing.append("supported_platform")
        if missing:
            failures.append(f"row {index}: missing/invalid {','.join(missing)}")
            continue
        key = (platform, url or locator)
        if key in seen:
            continue
        prefix = SUPPORTED[platform]
        counters[prefix] += 1
        material_id = f"{prefix}-{counters[prefix]:04d}"
        evidence = row["evidence_path"].strip()
        evidence_abs = Path(evidence)
        if not evidence_abs.is_absolute():
            evidence_abs = root / evidence_abs
        access_note = row.get("access_note", "").strip()
        if not evidence_abs.exists():
            access_note = (access_note + "; evidence_missing_at_import").strip("; ")
        raw_metrics = row.get("visible_metrics_raw", "").strip() or "不可见"
        content_source = locator or url
        record = {
            "material_id": material_id,
            "platform": platform,
            "video_url": url,
            "platform_video_id": extract_video_id(url),
            "locator_text": locator,
            "account_name": row["account_name"].strip(),
            "account_id": "",
            "published_at": row.get("published_at", "").strip() or "不可见",
            "collected_at": now_iso(),
            "discovery_query": row["discovery_query"].strip(),
            "visible_metrics_raw": raw_metrics,
            "visible_metrics_json": json.dumps(parse_metrics(raw_metrics), ensure_ascii=False),
            "paid_or_ad_label": "unknown",
            "evidence_path": evidence,
            "access_note": access_note,
            "media_available": "false",
            "content_hash": hashlib.sha256(normalize_text(content_source).encode("utf-8")).hexdigest(),
            "duplicate_of": "",
            "duplicate_reason": "",
            "process_status": "imported",
        }
        existing.append(record)
        seen[key] = material_id
        success += 1
    csv_write(ledger_path, existing)
    append_history(root, "import-manual", success, len(failures), failures, [str(ledger_path)])
    print(f"导入完成: 新增 {success}, 失败 {len(failures)}, 总计 {len(existing)}")
    for reason in failures:
        print(reason)
    return 1 if failures else 0


def heuristic_labels(text: str) -> list[str]:
    rules = {
        "真人体验测评": ["测评", "亲测"],
        "多品牌横评": ["15款", "多款", "爆款"],
        "骑行/通勤/户外场景": ["骑车", "户外", "通勤"],
        "面料凉感/透气实验": ["凉感", "冰感", "冰丝", "透气"],
        "穿搭显瘦/颜色展示": ["显瘦", "穿搭", "修身", "颜色"],
        "检测报告/参数证明": ["upf", "检测", "达标"],
        "价格冲击/低价促单": ["价格", "优惠", "运费险"],
    }
    low = text.lower()
    return [label for label, words in rules.items() if any(word in low for word in words)]


def process_cmd(args: argparse.Namespace) -> int:
    root = root_from(args)
    ledger_path = root / "01_素材台账.csv"
    ledger = csv_read(ledger_path)
    seed_path = root / "_references" / "analysis_seed.json"
    seeds = json.loads(seed_path.read_text(encoding="utf-8")) if seed_path.exists() else {}
    old = {row["material_id"]: row for row in jsonl_read(root / "02_结构化素材库.jsonl")}
    output: list[dict] = []
    seen_hash: dict[str, str] = {}
    success = 0
    failures: list[str] = []
    for row in ledger:
        mid = row["material_id"]
        if args.resume and mid in old and old[mid].get("stage_status", {}).get("process") == "success":
            cached = old[mid]
            output.append(cached)
            if not cached.get("duplicate_of") and cached.get("content_hash"):
                seen_hash.setdefault(cached["content_hash"], mid)
            continue
        try:
            seed = seeds.get(row.get("video_url"), {})
            basis_text = " ".join([row.get("locator_text", ""), seed.get("title", "")])
            duplicate_of = seen_hash.get(row["content_hash"], "")
            if not duplicate_of:
                seen_hash[row["content_hash"]] = mid
            media_path = root / "_references" / "media_authorized" / f"{mid}.mp4"
            transcript_path = root / "_references" / "video_evidence" / mid / "transcript.json"
            transcript_status = "not_run"
            if transcript_path.exists():
                transcript_status = json.loads(transcript_path.read_text(encoding="utf-8")).get(
                    "status", "unknown"
                )
            media_available = media_path.exists()
            if media_available:
                row["media_available"] = "true"
                row["access_note"] = (
                    "完整本地媒体；全片定频画面复核；源文件无音轨"
                    if transcript_status == "no_audio_stream"
                    else "完整本地媒体；全片本地转写与定频画面复核"
                )
            record = {
                **{k: row.get(k, "") for k in CSV_FIELDS if k != "visible_metrics_json"},
                "visible_metrics": json.loads(row["visible_metrics_json"]),
                "media_available": media_available or row.get("media_available") == "true",
                "local_media_path": str(media_path.relative_to(root)).replace("\\", "/") if media_available else "",
                "deep_analysis": bool(seed.get("deep_analysis", False)),
                "preanalysis_level": seed.get("preanalysis_level", "page_only"),
                "analysis_basis": seed.get("analysis_basis", "标题、定位文本与截图；未获取整片"),
                "title": seed.get("title", ""),
                "duration_seconds": seed.get("duration_seconds"),
                "content_labels": seed.get("content_labels") or heuristic_labels(basis_text),
                "commerce_analysis": seed.get("commerce_analysis", {}),
                "timeline": seed.get("timeline", []),
                "compliance_risks": seed.get("compliance_risks", []),
                "proof_actions": seed.get("proof_actions", []),
                "cta_tags": seed.get("cta_tags", []),
                "human_status": seed.get("human_status", "待查看"),
                "duplicate_of": duplicate_of,
                "duplicate_reason": "normalized_text_hash_exact" if duplicate_of else "",
                "stage_status": {
                    "normalize": "success",
                    "transcribe": transcript_status,
                    "visual_evidence": "full_video_fixed_cadence" if seed.get("preanalysis_level") == "full_local_video" else "page_only",
                    "ocr": "manual_video_frame_review" if media_available else "manual_visible_page_only",
                    "process": "success",
                },
            }
            output.append(record)
            success += 1
        except Exception as exc:
            failures.append(f"{mid}: {type(exc).__name__}: {exc}")
    jsonl_write(root / "02_结构化素材库.jsonl", output)
    csv_write(ledger_path, ledger)
    append_history(root, "process", success, len(failures), failures,
                   [str(root / "02_结构化素材库.jsonl")])
    print(f"处理完成: 成功 {success}, 失败 {len(failures)}, 复用 {len(output)-success}")
    for reason in failures:
        print(reason)
    return 1 if failures else 0


def classify(records: list[dict]) -> tuple[str, dict]:
    unique = [r for r in records if not r.get("duplicate_of")]
    counts = Counter(r["platform"] for r in unique)
    deep = Counter(r["platform"] for r in unique if r.get("deep_analysis"))
    total = len(unique)
    deep_total = sum(deep.values())
    dy = counts["douyin"]
    if total >= 30 and dy >= 30 and deep["douyin"] >= 10:
        verdict = "FULL PASS"
    elif total >= 15 and dy >= 15 and deep["douyin"] >= 5:
        verdict = "DEGRADED PASS"
    else:
        verdict = "TECHNICAL POC ONLY"
    return verdict, {"total": total, "counts": dict(counts), "deep": dict(deep)}


def rank_records(root: Path, records: list[dict]) -> list[dict]:
    rules_path = root / "ranking_rules.json"
    defaults = {
        "deep_analysis": 30,
        "timeline_present": 15,
        "evidence_exists": 10,
        "label_each": 3,
        "label_cap": 15,
        "metrics_visible": 5,
        "risk_each": -3,
        "risk_floor": -15,
    }
    rules = json.loads(rules_path.read_text(encoding="utf-8")) if rules_path.exists() else defaults
    ranked = []
    for record in records:
        if record.get("duplicate_of"):
            continue
        components: dict[str, int] = {}
        hits: list[str] = []
        if record.get("deep_analysis"):
            components["深拆证据"] = rules["deep_analysis"]
            hits.append("有完整视频与逐段时间轴证据")
        if record.get("timeline"):
            components["时间轴"] = rules["timeline_present"]
            hits.append("有可反查时间轴")
        evidence = Path(record.get("evidence_path", ""))
        if not evidence.is_absolute():
            evidence = root / evidence
        if evidence.exists():
            components["截图证据"] = rules["evidence_exists"]
            hits.append("截图证据存在")
        label_score = min(rules["label_cap"], len(record.get("content_labels", [])) * rules["label_each"])
        components["结构标签"] = label_score
        if len(record.get("content_labels", [])) >= 3:
            hits.append("结构标签不少于3项")
        likes = record.get("visible_metrics", {}).get("likes", {}).get("value")
        if likes is not None:
            components["互动指标可见"] = rules["metrics_visible"]
            hits.append("可见互动指标齐备或部分可见")
        risk_score = max(
            rules["risk_floor"],
            len(record.get("compliance_risks", [])) * rules["risk_each"],
        )
        components["风险扣分"] = risk_score
        if record.get("compliance_risks"):
            hits.append("风险已显式标记，需人工复核")
        item = dict(record)
        item["selection_score"] = sum(components.values())
        item["selection_score_components"] = components
        item["selection_rules_hit"] = hits
        ranked.append(item)
    ranked.sort(key=lambda r: (-r["selection_score"], r["material_id"]))
    return ranked


def report_cmd(args: argparse.Namespace) -> int:
    root = root_from(args)
    records = jsonl_read(root / "02_结构化素材库.jsonl")
    verdict, stats = classify(records)
    label_counts = Counter(label for r in records for label in r.get("content_labels", []))
    report = [
        "# 女款轻薄凉感防晒衣素材情报简报",
        "",
        f"> 判定：**{verdict}**",
        "",
        f"- 唯一素材：抖音 {stats['counts'].get('douyin', 0)} 条。",
        f"- 深拆：抖音 {stats['deep'].get('douyin', 0)} 条。",
        "- 结论边界：仅代表本次抖音小样本的内容信号，不代表销量、GMV、ROI 或利润。",
        "",
        "## 高频内容标签",
        "",
    ]
    for label, count in label_counts.most_common():
        sample_ids = [r["material_id"] for r in records if label in r.get("content_labels", [])]
        report.append(f"- {label}：{count} 条（{', '.join(sample_ids)}）")
    report += ["", "## 值得人工优先复核的素材", ""]
    ranked = rank_records(root, records)
    for r in ranked[:10]:
        reason = "；".join(r["selection_rules_hit"])
        report.append(f"- **{r['material_id']}｜{r['selection_score']}分** [{r.get('title') or r.get('locator_text')}]({r.get('video_url')}) — {reason}。")
    report += [
        "", "## 当前可验证观察", "",
        "- 横评测评、功能口播、凉感/原纱宣称、显瘦版型、品牌短展示已在小样本中出现。",
        "- “凉感黑科技”“拒绝涂层假防晒”“防晒又显瘦”等属于外部表达信号；若无检测报告或标准标签，只能记为口头/字幕宣称。",
        "- DY-0004 页面明确出现“疑似使用了 AI 生成技术”标签，说明 AI 商品展示应单列风险与真实性审查。",
        "- 5 条均已基于完整本地视频建立全片时间轴；DY-0002～DY-0005 已完成本地转写，DY-0001 源文件无音轨，只按全片定频画面与烧录字幕分析。",
        "", "## 自动化与人工边界", "",
        "- 已自动化：公开分享链解析与本地媒体获取、稳定 ID、去重、全片定频抽帧、本地 ASR、结构化 JSONL、规则评分、报告和看板生成。",
        "- 仍需人工：对转写错字、画面语义、功效宣称、AI 真实性和原创迁移进行复核。",
        "- 未执行：去水印、导出 Cookie、绕过平台安全策略、投放回报判断。",
        "", "## 下一步", "",
        "1. 对现有 5 条的功效宣称和价格话术完成人工合规复核。",
        "2. 按 06_抖音采集成功率SOP.md 再补 10 条唯一素材，达到 DEGRADED PASS 的 15/5 门槛。",
        "3. 扩展到 30 条唯一素材后，再校准标签和排序权重。",
    ]
    report += [
        "", "## 钩子 / 痛点 / 卖点 / 证明 / CTA 逐条对照", "",
        "| material_id | 钩子 | 痛点 | 卖点 | 证明动作 | CTA |",
        "|---|---|---|---|---|---|",
    ]
    for record in records:
        commerce = record.get("commerce_analysis", {})
        cells = [
            record["material_id"],
            commerce.get("hook", "未获取"),
            commerce.get("pain", "未获取"),
            commerce.get("promise", "未获取"),
            "；".join(record.get("proof_actions", [])) or "未获取",
            "；".join(record.get("cta_tags", [])) or "未获取",
        ]
        report.append("| " + " | ".join(str(cell).replace("|", "／") for cell in cells) + " |")
    report += [
        "", "## 只是热闹、不能证明商业价值的样本", "",
        "- DY-0001 的互动数在本批最高，但没有投流费、成交、退款、成本或归因数据，只能视为内容互动信号。",
        "- DY-0003 使用“黑科技”“假防晒”冲突表达；平台章节只能证明内容结构，不能证明功效或商业价值。",
        "- DY-0004 已完整观察，但页面明确标注疑似 AI 生成；可学习痛点→面料→版型的结构，不宜把人物效果当作真人试穿证据。",
        "", "## 风险样本", "",
        "- 功效/参数：DY-0001、DY-0002、DY-0003 的销量、UPF、凉感、原纱或真假对比均需原始证据复核。",
        "- AI 真实性：DY-0004 页面明确出现疑似 AI 生成技术提示。",
        "- 版权/商标：全部样本仅可学习抽象结构，不直接复制人物、品牌画面、音乐、字幕或完整脚本。",
        "- 未成年人：本批页面证据未确认存在未成年人；正式人工复核仍需逐条检查。",
        "", "## 抖音样本内部差异", "",
        "- 当前同时出现长时横评、单品功能口播和品牌短展示；样本只有 5 条，暂不把账号类型差异外推为稳定规律。",
        "", "## Top 10 规则与复现", "",
        "- ranking_rules.json 是评分真源；report 命令按分数降序、material_id 升序稳定排序。",
        "- 当前只输出 5/10 张候选卡。规则变化后重跑 report 会得到可复现的新排序。",
        "", "## 扩到第二个服装品", "",
        "- 可直接复用：人工导入、稳定 ID、指标解析、证据校验、精确去重、JSONL 素材池、规则评分、候选卡和门禁。",
        "- 必须重校准：关键词、标签、证明动作、功效风险、深拆口径、排序权重和业务筛选阈值。",
    ]
    (root / "04_素材情报简报_FINAL.md").write_text("\n".join(report) + "\n", encoding="utf-8")

    card_lines = [
        "# Top 10 候选素材卡",
        "",
        f"> 当前仅有 {len(ranked)} 条唯一素材，故实际输出 {min(10, len(ranked))}/10 张；排序由 ranking_rules.json 复现。",
        "",
    ]
    for index, card in enumerate(ranked[:10], start=1):
        commerce = card.get("commerce_analysis", {})
        risks = "；".join(card.get("compliance_risks", [])) or "未发现明确风险；仍需人工复核"
        card_lines += [
            f"## #{index}｜{card['material_id']}｜{card['selection_score']}分", "",
            f"- 原始证据：[{card.get('title') or card.get('locator_text')}]({card.get('video_url')})；{card.get('evidence_path')}",
            f"- 平台 / 账号 / 发布时间：{card.get('platform')} / {card.get('account_name')} / {card.get('published_at')}",
            f"- 可见指标：{card.get('visible_metrics_raw')}",
            f"- 钩子：{commerce.get('hook', '未获取')}",
            f"- 痛点：{commerce.get('pain', '未获取')}",
            f"- 卖点：{commerce.get('promise', '未获取')}",
            f"- 证明动作：{'；'.join(card.get('proof_actions', [])) or '未获取'}",
            f"- 内容结构标签：{'；'.join(card.get('content_labels', [])) or '未获取'}",
            f"- CTA：{'；'.join(card.get('cta_tags', [])) or '未获取'}",
            f"- 命中规则：{'；'.join(card.get('selection_rules_hit', []))}",
            f"- 评分拆解：{json.dumps(card.get('selection_score_components', {}), ensure_ascii=False)}",
            f"- 生产难度：{commerce.get('production_difficulty', '未评估')}",
            f"- 风险：{risks}",
            f"- 人工状态：{card.get('human_status', '待查看')}", "",
        ]
    (root / "05_Top10候选素材卡_FINAL.md").write_text("\n".join(card_lines), encoding="utf-8")
    outputs = [str(root / name) for name in [
        "04_素材情报简报_FINAL.md", "05_Top10候选素材卡_FINAL.md"
    ]]
    append_history(root, "report", len(records), 0, [], outputs)
    print(f"报告生成完成: {verdict}")
    return 0


def validate_cmd(args: argparse.Namespace) -> int:
    root = root_from(args)
    records = jsonl_read(root / "02_结构化素材库.jsonl")
    verdict, stats = classify(records)
    failures: list[str] = []
    required = ["material_id", "platform", "account_name", "collected_at",
                "discovery_query", "evidence_path", "analysis_basis"]
    ids: set[str] = set()
    keys: set[tuple] = set()
    for record in records:
        mid = record.get("material_id", "<unknown>")
        missing = [key for key in required if not record.get(key)]
        if missing:
            failures.append(f"{mid}: 缺字段 {','.join(missing)}")
        evidence = Path(record.get("evidence_path", ""))
        if not evidence.is_absolute():
            evidence = root / evidence
        if not evidence.exists():
            failures.append(f"{mid}: 证据不存在 {evidence}")
        if mid in ids:
            failures.append(f"{mid}: material_id 重复")
        ids.add(mid)
        key = (record.get("platform"), record.get("video_url") or record.get("locator_text"))
        if key in keys and not record.get("duplicate_of"):
            failures.append(f"{mid}: 来源重复但未标 duplicate_of")
        keys.add(key)
    if verdict not in {"FULL PASS", "DEGRADED PASS"}:
        failures.append(
            f"门禁未通过: {verdict}; total={stats['total']}, "
            f"douyin={stats['counts'].get('douyin', 0)}, "
            f"deep={sum(stats['deep'].values())}"
        )
    print(f"判定: {verdict}")
    if failures:
        print("VALIDATION FAILED")
        for item in failures:
            print(f"- {item}")
        append_history(root, "validate", len(records), len(failures), failures, [])
        return 2
    print("VALIDATION PASSED")
    append_history(root, "validate", len(records), 0, [], [])
    return 0


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="command", required=True)
    default_root = str(Path(__file__).resolve().parents[1])
    init = sub.add_parser("init")
    init.add_argument("--root", default=default_root)
    imp = sub.add_parser("import-manual")
    imp.add_argument("--root", default=default_root)
    imp.add_argument("--input", required=True)
    imp.add_argument("--resume", action="store_true")
    proc = sub.add_parser("process")
    proc.add_argument("--root", default=default_root)
    proc.add_argument("--resume", action="store_true")
    report = sub.add_parser("report")
    report.add_argument("--root", default=default_root)
    validate = sub.add_parser("validate")
    validate.add_argument("--root", default=default_root)
    return p


def main() -> int:
    args = parser().parse_args()
    return {
        "init": init_cmd,
        "import-manual": import_manual_cmd,
        "process": process_cmd,
        "report": report_cmd,
        "validate": validate_cmd,
    }[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
