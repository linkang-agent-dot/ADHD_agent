"""X3 网页版节日活动 · 多语言包（H5 成品包只内嵌了中文，这里按游戏多语言表现生成目标语言包）

H5 里的中文有三处，各自的换法：
  1. ee.localization（6000+ 条 Text_/TXT_ 文案）→ 按 key 直接取目标语言
  2. fB 配置快照（活动名、道具名、礼包名、各表文本字段）→ key = TXT_<表>_<字段>_<ID>（导表规则），取得到就换
  3. prefab 节点上的静态文字（导出时多语言 key 大多丢了，只剩中文）→ 中文反查 cn 表得 key 再取目标语言
产物是一段 JS：window.__X3LANG（数据）+ __x3L_ee / __x3L_fb（H5 解析两块内嵌 JSON 时调用，见补丁 P0）。
  python x3_webactv_lang.py <lang> [--out lang.js]   # 打印覆盖统计
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_i18n_bytes  # noqa: E402
import x3_webactv_bundle  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_JS = os.path.join(HERE, "_webactv_cache", "activity.js")
DEFAULT_I18N = r"C:\x3p-wt-webactv\client\Assets\Res\Config\ProtoGen\i18n"
TEXTKEYS = os.path.join(HERE, "x3_webactv_textkeys_cn.json")
CJK = re.compile(r"[\u4e00-\u9fff]")

_RUNTIME_JS = r"""
window.__x3L_ee=function(s){var o=JSON.parse(s),X=window.__X3LANG;if(!X)return o;
if(o.localization)for(var k in X.L)o.localization[k]=X.L[k];
for(var pk in o.panels){(o.panels[pk].nodes||[]).forEach(function(n){(n.components||[]).forEach(function(c){var d=c.data;
if(!d||typeof d.m_Text!=="string"||!d.m_Text)return;var k=d.languageKey||d.m_LanguageKey||d.m_Key;
if(k&&X.L[k]!=null)d.m_Text=X.L[k];else if(X.R[d.m_Text]!=null)d.m_Text=X.R[d.m_Text];});});}
return o};
window.__x3L_fb=function(s){var o=JSON.parse(s),X=window.__X3LANG;if(!X)return o;
(o.activities||[]).forEach(function(a){var t=X.A[a.cfgId];if(t){if(t[0])a.title=t[0];if(t[1])a.description=t[1];}});
for(var id in (o.items||{})){var t=X.I[id];if(t){o.items[id].name=t;o.items[id].nameKey=t;}}
for(var tn in X.T){var rows=o.tables&&o.tables[tn];if(!rows)continue;var m=X.T[tn];
rows.forEach(function(r){var f=m[r.ID];if(f)for(var k in f)r[k]=f[k];});}
return o};
"""


def build(lang, js_path=DEFAULT_JS, i18n_dir=DEFAULT_I18N):
    """返回 (js 文本, 统计)。lang 为 cn 时返回空包（H5 原样中文）。"""
    if lang in ("", "cn", None):
        return "window.__X3LANG=null;", {}
    target = x3_i18n_bytes.load(os.path.join(i18n_dir, f"{lang}.bytes"))
    cn = x3_i18n_bytes.load(os.path.join(i18n_dir, "cn.bytes"))
    # 中文 → key：同一句中文多个 key 时优先 Text_（界面通用文案），其次 LC_，最后 TXT_
    rank = lambda k: 0 if k.startswith("Text_") else 1 if k.startswith("LC_") else 2
    rev = {}
    for k, v in cn.items():
        if v and (v not in rev or rank(k) < rank(rev[v])):
            rev[v] = k

    ee, fb = x3_webactv_bundle.load(js_path)
    st = {"localization": 0, "localization_total": len(ee.get("localization", {})), "prefab": 0, "prefab_cjk": 0,
          "tables": 0, "items": 0, "activities": 0}
    L, R = {}, {}
    # 宿主外壳（金砖不足弹窗）用的游戏文案，见 x3_webactv_host.js
    # 以及补丁 P19/P21 改用的客户端同款 key（H5 原表里没有）
    for k in ("TXT_Item_Name_1700", "Text_Gold_Brick_Notice1", "Text_Gold_Brick_Notice3", "Text_Cancel",
              "TXT_ActvFlashSale_EndIn", "TXT_ActvFlashSale_StartIn", "Text_Actv_Visit_Stage_Reward_tip"):
        if target.get(k):
            L[k] = target[k]
    for k in ee.get("localization", {}):
        if target.get(k):
            L[k] = target[k]
            st["localization"] += 1

    def add_rev(text):
        k = rev.get(text)
        if k and target.get(k) and target[k] != text:
            R[text] = target[k]
            return True
        return False

    for p in ee.get("panels", {}).values():
        for n in p.get("nodes", []):
            for c in n.get("components", []):
                d = c.get("data") or {}
                t = d.get("m_Text")
                if not isinstance(t, str) or not CJK.search(t):
                    continue
                st["prefab_cjk"] += 1
                k = d.get("languageKey") or d.get("m_LanguageKey") or d.get("m_Key")
                if k and target.get(k):
                    L[k] = target[k]
                    st["prefab"] += 1
                elif add_rev(t):
                    st["prefab"] += 1
    # 补丁 P15 用的「路径→中文」表也走反查，补丁里取 __X3LANG.R
    if os.path.isfile(TEXTKEYS):
        for m in json.load(open(TEXTKEYS, encoding="utf-8")).values():
            for t in m.values():
                add_rev(t)

    # H5 媒体清单（皮肤视频/立绘的 name 等，补丁 P20 用）里的中文名也走反查
    src = open(js_path, encoding="utf-8").read()
    i, j = src.find("const a1="), src.find("NA=a1")
    if 0 <= i < j:
        for t in re.findall(r'"?name"?:"([^"]*[一-鿿][^"]*)"', src[i:j]):
            add_rev(t)

    A = {}
    for a in fb.get("activities", []):
        cid = a.get("cfgId")
        A[cid] = [target.get(f"TXT_ActvOnline_ActvName_{cid}", ""), target.get(f"TXT_ActvOnline_ActvDesc_{cid}", "")]
        st["activities"] += 1 if A[cid][0] else 0
    I = {}
    for iid in fb.get("items", {}):
        if target.get(f"TXT_Item_Name_{iid}"):
            I[iid] = target[f"TXT_Item_Name_{iid}"]
            st["items"] += 1
    T = {}
    for tn, rows in fb.get("tables", {}).items():
        for r in rows if isinstance(rows, list) else rows.values():
            rid = r.get("ID")
            for f, v in r.items():
                if isinstance(v, str) and CJK.search(v):
                    key = f"TXT_{tn}_{f}_{rid}"
                    if target.get(key):
                        T.setdefault(tn, {}).setdefault(str(rid), {})[f] = target[key]
                        st["tables"] += 1
    data = {"lang": lang, "L": L, "R": R, "A": A, "I": I, "T": T}
    js = "window.__X3LANG=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";" + _RUNTIME_JS
    st["reverse"] = len(R)
    return js, st


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lang")
    ap.add_argument("--js", default=DEFAULT_JS)
    ap.add_argument("--i18n", default=DEFAULT_I18N)
    ap.add_argument("--out")
    a = ap.parse_args()
    js, st = build(a.lang, a.js, a.i18n)
    print(json.dumps(st, ensure_ascii=False), f"{len(js) / 1024:.0f} KB")
    if a.out:
        open(a.out, "w", encoding="utf-8").write(js)


if __name__ == "__main__":
    main()
