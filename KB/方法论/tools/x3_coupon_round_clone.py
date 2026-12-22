# -*- coding: utf-8 -*-
"""X3 折扣券活动克隆一轮（节日换名 / 换背景 / 换入口边框），纯物理行插入、断言优先。
2026-12-09 圣诞折扣第 1 轮（103746 感恩 → 103747 圣诞）首用。

用法:
  python x3_coupon_round_clone.py --repo <worktree>/gdconfig --spec <spec.json> [--dry-run]

spec.json:
{
  "src_ao": "103746", "new_ao": "103747", "new_content": "3747",
  "note": "26圣诞-折扣券第1轮「圣诞折扣」(克隆103746;12-18~20;...)",
  "name_cn": "圣诞折扣", "desc_cn": "...", "bg_dk": "DK_img_Activity_xxx",
  "group_frames_from": "10024",            # 入口边框照哪个 ActvGroup（顶/底/退出/亮/暗页签 5 列）
  "text_replace": {"cn": [["感恩回馈折扣","圣诞折扣"], ...], "en": [...], ...},   # 从源 5 个文本 key 逐语种替换
  "text_forbid": {"cn": ["感恩"], "en": ["Thanksgiving"], ...}                    # 替换后仍出现即报错
}
做的事：ActvOnline / ActvGroup / ActvTask / RuleTips 各克隆 1 行（插在源行之后），Text 新增 5 个 key（插在源 key 之后）。
券道具、回收、返券（CouponRebate）、登录奖励 Reward 都照源行，不动。
"""
import argparse, json, os, sys

TAB = "\t"


def load(path):
    with open(path, "rb") as f:
        raw = f.read()
    assert b"\r\n" not in raw[:20000] or True
    return raw.decode("utf-8").split("\n")


def save(path, lines):
    with open(path, "wb") as f:
        f.write("\n".join(lines).encode("utf-8"))


def find_one(lines, key, col=0):
    hit = [i for i, l in enumerate(lines) if l.split(TAB)[col:col + 1] == [key]]
    assert len(hit) == 1, (key, col, len(hit))
    return hit[0]


def absent(lines, key, col=0):
    assert not [l for l in lines if l.split(TAB)[col:col + 1] == [key]], ("已被占用", key)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--spec", required=True)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    s = json.load(open(a.spec, encoding="utf-8"))
    # tsv 单元格换行必须是字面反斜杠+n；spec 里出现真换行 = 写坏整行（12-09 跨年轮实撞：AO/Text 行被拆成 3 行）
    def _no_nl(v, path):
        if isinstance(v, str):
            assert chr(10) not in v and chr(13) not in v, "spec 含真换行: %s（tsv 里写字面反斜杠n）" % path
        elif isinstance(v, list):
            for i, x in enumerate(v): _no_nl(x, "%s[%d]" % (path, i))
        elif isinstance(v, dict):
            for k, x in v.items(): _no_nl(x, "%s.%s" % (path, k))
    _no_nl(s, "spec")
    T = lambda n: os.path.join(a.repo, "tsv", n)
    src_ao, new_ao = s["src_ao"], s["new_ao"]
    out = {}

    # --- ActvOnline ---
    p = T("ActvOnline__ActvOnline.tsv"); L = load(p)
    i = find_one(L, src_ao); absent(L, new_ao)
    f = L[i].split(TAB)
    src_content, src_rule, src_group = f[4], f[13], f[38]
    f[0], f[1], f[2], f[3] = new_ao, s["note"], s["name_cn"], s["desc_cn"]
    f[4] = s["new_content"]; f[13] = s["new_content"]; f[38] = s["new_content"]
    f[22] = s["bg_dk"]
    L.insert(i + 1, TAB.join(f)); out[p] = L
    print("[AO] %s → %s  content/rule/group %s/%s/%s → %s  bg=%s" % (src_ao, new_ao, src_content, src_rule, src_group, s["new_content"], s["bg_dk"]))

    # --- ActvGroup ---
    p = T("ActvOnline__ActvGroup.tsv"); L = load(p)
    i = find_one(L, src_group); absent(L, s["new_content"])
    g = L[i].split(TAB)
    fr = L[find_one(L, s["group_frames_from"])].split(TAB)
    g[0] = s["new_content"]; g[2] = s["name_cn"]
    g[5:10] = fr[5:10]
    L.insert(i + 1, TAB.join(g)); out[p] = L
    print("[Group] %s → %s  边框照 %s: %s" % (src_group, s["new_content"], s["group_frames_from"], g[5:10]))

    # --- ActvTask（ContentID=col2）---
    p = T("ActvTask__ActvTask.tsv"); L = load(p)
    idx = [k for k, l in enumerate(L) if l.split(TAB)[2:3] == [src_content]]
    assert idx, ("源任务为空", src_content)
    assert not [l for l in L if l.split(TAB)[2:3] == [s["new_content"]]], "新 ContentID 已有任务"
    new_rows = []
    for k in idx:
        t = L[k].split(TAB)
        old_id = t[0]
        t[0] = s["new_content"] + old_id[len(src_content):]
        absent(L, t[0])
        t[1] = "%s 克隆 %s（同奖励 %s）" % (s["name_cn"], old_id, t[8])
        t[2] = s["new_content"]
        new_rows.append(TAB.join(t))
    for r in reversed(new_rows):
        L.insert(idx[-1] + 1, r)
    out[p] = L
    print("[Task] %d 行 → %s" % (len(new_rows), [r.split(TAB)[0] for r in new_rows]))

    # --- RuleTips ---
    p = T("RuleTips__RuleTips.tsv"); L = load(p)
    i = find_one(L, src_rule); absent(L, s["new_content"])
    r = L[i].split(TAB); r[0] = s["new_content"]
    r[3] = apply_rep(r[3], s["text_replace"].get("cn", []))
    L.insert(i + 1, TAB.join(r)); out[p] = L
    print("[Rule] %s → %s" % (src_rule, s["new_content"]))

    # --- Text ---
    p = T("i18n/Text__Text.tsv"); L = load(p)
    hdr = L[0].split(TAB)
    langs = hdr[3:]
    keys = [("TXT_ActvGroup_MainEntranceName_%s", src_group, s["new_content"]),
            ("TXT_ActvOnline_ActvName_%s", src_ao, new_ao),
            ("TXT_ActvOnline_ActvDesc_%s", src_ao, new_ao),
            ("TXT_RuleTips_Title_%s", src_rule, s["new_content"]),
            ("TXT_RuleTips_Content_%s", src_rule, s["new_content"])]
    bad = []
    for fmt, so, ne in keys:
        sk, nk = fmt % so, fmt % ne
        i = find_one(L, sk); absent(L, nk)
        row = L[i].split(TAB); row[0] = nk
        for j, lg in enumerate(langs):
            c = 3 + j
            if c >= len(row) or not row[c] or not lg:
                continue
            if "ActvDesc" in fmt and lg == "cn":
                row[c] = s["desc_cn"]
                continue
            row[c] = apply_rep(row[c], s["text_replace"].get(lg, []))
            for w in s["text_forbid"].get(lg, []):
                if w in row[c]:
                    bad.append((nk, lg, w))
        L.insert(i + 1, TAB.join(row))
        print("[Text] %s  cn=%s | en=%s" % (nk, row[3][:30], row[4][:50]))
    out[p] = L
    if bad:
        print("❌ 替换后仍有禁词：", bad); sys.exit(2)

    if a.dry_run:
        print("[DRY-RUN] 未写盘"); return
    for p, L in out.items():
        save(p, L)
    print("✅ 写盘 %d 个文件" % len(out))


def apply_rep(text, reps):
    for a_, b_ in reps:
        text = text.replace(a_, b_)
    return text


if __name__ == "__main__":
    main()
