"""从 H5 成品包 activity.js 里取出内嵌的两大块数据（JS 模板字符串里的 JSON）：
  ee = 界面（prefab 节点树 + 中文文案表 localization），fB = 配置快照（活动 + 各配置表）
  python x3_webactv_bundle.py <activity.js>   # 打印两块的结构概况
"""
import json
import sys


def _template_body(s, anchor):
    """anchor 之后紧跟一个 `...` 模板字符串，按 JS 规则还原转义，返回 (内容, 起, 止)。"""
    i = s.index(anchor) + len(anchor)
    if s[i] != "`":
        raise ValueError(f"{anchor} 后面不是模板字符串")
    out, j = [], i + 1
    while True:
        c = s[j]
        if c == "\\":
            n = s[j + 1]
            out.append({"`": "`", "\\": "\\", "$": "$"}.get(n, "\\" + n))
            j += 2
            continue
        if c == "`":
            return "".join(out), i, j
        out.append(c)
        j += 1


def load(path):
    s = open(path, encoding="utf-8").read()
    ee = json.loads(_template_body(s, "const ee=JSON.parse(")[0])
    fb = json.loads(_template_body(s, "const fB=JSON.parse(")[0])
    return ee, fb


if __name__ == "__main__":
    ee, fb = load(sys.argv[1])
    print("ee:", list(ee.keys()), "localization", len(ee.get("localization", {})))
    print("fB:", {k: (len(v) if isinstance(v, (list, dict)) else v) for k, v in fb.items()})
