# -*- coding: utf-8 -*-
"""把 anniv_scan_blockA.py 的 TC 豁免判定从「硬编码类型表」改成「直接读 PostProcessData.py」

起因：我手抄的 SKIP_TC_TYPES 漏了 ACTV_TYPE_MULTI_STAGE_RANK=7 和 ACTV_TYPE_RESIGN=14，
对 batch12 的庆功宴/签到报了 6 条假阳性（导表 exit 0 才是权威）。
手抄一份会随上游变化过期 —— 改成从源头解析，并把「有绑定行」这条豁免路径也纳入判定。
"""
import io
p = r'C:\ADHD_agent\KB\产出-数值设计\X3_周年庆\配置克隆脚本\anniv_scan_blockA.py'
s = io.open(p, encoding='utf-8', newline='').read()
old_start = s.index('# ---------- 5. AO 必填项 ----------')
old_end = s.index('# ---------- 6. FK 完整性 ----------')
new = '''# ---------- 5. AO 必填项（TC 豁免表直接从 PostProcessData.py 解析，不手抄） ----------
def load_tc_exempt_types():
    """从导表脚本解析 SKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE 的真实取值集合。
    手抄一份会过期：我抄的那版漏了 MULTI_STAGE_RANK=7 / RESIGN=14，
    对庆功宴和签到报了 6 条假阳性（导表 exit 0 才是权威）。"""
    src = os.path.join(os.path.abspath(args.repo), "Tools", "table_exporter", "PostProcessData.py")
    if not os.path.isfile(src):
        return None
    txt = io.open(src, encoding="utf-8", errors="replace").read()
    name2val = {m.group(1): int(m.group(2))
                for m in re.finditer(r"\b(ACTV_TYPE_\w+)\s*=\s*(\d+)", txt)}
    m = re.search(r"SKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE\s*=\s*set\(\{([^}]*)\}\)", txt, re.S)
    if not m:
        return None
    return {name2val[n] for n in re.findall(r"ACTV_TYPE_\w+", m.group(1)) if n in name2val}

SKIP_TC_TYPES = load_tc_exempt_types()
if SKIP_TC_TYPES is None:
    notes.append("[5] ⚠️ 解析不到 PostProcessData.py 的 TC 豁免表，本项跳过（别当成通过）")
else:
    notes.append("[5] TC 豁免类型 %d 个（从 PostProcessData.py 实读）" % len(SKIP_TC_TYPES))
# 「有 ActvGroupSchedule 绑定行」也是一条豁免路径
bound = {ln.split("\t")[4] for ln in rd("ActvOnline__ActvGroupSchedule.tsv")
         if len(ln.split("\t")) > 4 and ln.split("\t")[0].strip().isdigit()}
for aid in NEW_AO:
    if aid not in ao:
        continue
    r = ao[aid]
    at = int(r[5]) if r[5].strip().isdigit() else -1
    if at != 8 and not r[17].strip():
        issues.append("[5] AO %s MailID 空（除 ActvType=8 外必填 101109）" % aid)
    tc = r[7].strip()
    if SKIP_TC_TYPES is not None and tc in ("", "0"):
        if at not in SKIP_TC_TYPES and aid not in bound:
            issues.append("[5] AO %s TC=%r：ActvType=%d 不在豁免表、也没有绑定行 → 需真 TC" % (aid, tc, at))

'''
s = s[:old_start] + new + s[old_end:]
io.open(p, 'w', encoding='utf-8', newline='').write(s)
print("扫描器第 5 项已改为实读豁免表 + 纳入绑定行路径")
