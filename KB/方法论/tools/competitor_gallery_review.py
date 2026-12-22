r"""竞品外显图库 leader 审查工具（标准见 KB\竞品节日限定知识库\美术资产\外显预览_审查合格标准.md）

用法:
  python -X utf8 competitor_gallery_review.py [--html D:\gamelab_cache\skin_catalog_8games_20261117\demo\index.html]
        [--kinds 主城外观,行军外观,行军拖尾,地图表情] [--per 6] [--out <目录>]
产出(默认 KB\竞品节日限定知识库\美术资产\审查接触表\<日期>\):
  sheet_<游戏>_<类型>.png   每组抽 --per 张（GIF 放首帧+中帧），图下标 名称/图源标签/自动旗标
  ledger.csv                每条核心记录一行：自动旗标 + 空的 leader_verdict / leader_note 列（leader 亲眼看完填）
  summary.md                各组 总数/有图/GIF/旗标计数
自动旗标只是提示，合格与否以 leader 按标准亲眼判定为准。
"""
import argparse, base64, collections, csv, datetime, io, json, os, random, statistics
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

DEF_HTML = r"D:\gamelab_cache\skin_catalog_8games_20261117\demo\index.html"
DEF_OUT = r"C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\审查接触表"


def load(html):
    s = open(html, encoding="utf-8").read()
    tag = 'id="resource-data">'
    a = s.find(tag) + len(tag)
    data=json.loads(s[a:s.find("</script>", a)])
    if data.get('metadata_delivery'):
        scripts=Path(__file__).resolve().parents[2]/'竞品节日限定知识库/scripts'
        assert (scripts/'gallery_test_support.py').is_file()
        sys.path.insert(0,str(scripts))
        from gallery_test_support import load_gallery_payload
        data=load_gallery_payload(html)
    if data.get('media_delivery',{}).get('mode')=='external_lazy':
        scripts=Path(__file__).resolve().parents[2]/'竞品节日限定知识库/scripts'
        assert (scripts/'gallery_external_media.py').is_file()
        sys.path.insert(0,str(scripts))
        from gallery_external_media import checked_media_path
        for media in data['image_pool'].values():
            media['local_path']=str(checked_media_path(Path(html).parent,media['url']))
    return data


def decode(uri):
    if not uri.startswith('data:'):return Image.open(uri)
    return Image.open(io.BytesIO(base64.b64decode(uri.split(",", 1)[1])))


def flat(im, bg=(42, 42, 40)):
    """透明图先铺到纯色底再转 RGB；直接 convert("RGB") 会露出透明像素残留色，看着像脏背景（11-19 误判 4 张）。"""
    x = im.convert("RGBA"); b = Image.new("RGBA", x.size, bg + (255,)); b.alpha_composite(x)
    return b.convert("RGB")


def contrast(im):
    g = im.convert("L").resize((64, 64))
    return statistics.pstdev(list(g.tobytes()))


def bg_dirty(im):
    """四边一圈像素：透明就算干净；不透明时颜色离散度高 → 疑似背景不干净（G6）。"""
    im.seek(0) if hasattr(im, "seek") else None
    x = im.convert("RGBA"); w, h = x.size
    px = [x.getpixel((i, 0)) for i in range(w)] + [x.getpixel((i, h - 1)) for i in range(w)] +          [x.getpixel((0, j)) for j in range(h)] + [x.getpixel((w - 1, j)) for j in range(h)]
    opaque = [p for p in px if p[3] > 200]
    if len(opaque) < len(px) * 0.3:
        return False
    return max(statistics.pstdev([p[c] for p in opaque]) for c in range(3)) > 18


def flags_for(r, pool, dup_names):
    f = []
    im_meta = r.get("image") or {}
    ref = im_meta.get("ref")
    if ref not in pool:
        return ["无图"], None
    label = im_meta.get("label", "")
    if "截图" in label or "实机参考" in label:
        f.append("截图封面?")
    if "制作中" in r.get("name", ""):
        f.append("占位?")
    if len(dup_names) > 1:
        f.append("同图不同名:" + "/".join(sorted(n for n in dup_names if n != r["name"]))[:30])
    try:
        im = decode(pool[ref].get('local_path') or pool[ref]["data_uri"])
    except Exception:
        return f + ["图解不开"], None
    w, h = im.size
    if h > w * 1.6:
        f.append("竖长图(疑截图)")
    if bg_dirty(im):
        f.append("背景不干净?")
    if max(w, h) < 160:
        f.append("分辨率低")
    if getattr(im, "n_frames", 1) > 1:
        im.seek(0)
        if contrast(im) < 10:
            f.append("首帧主体弱?")
    return f, im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--html", default=DEF_HTML)
    ap.add_argument("--kinds", default="主城外观,行军外观,行军拖尾,地图表情")
    ap.add_argument("--per", type=int, default=6)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    kinds = set(a.kinds.split(","))
    out = a.out or os.path.join(DEF_OUT, datetime.date.today().strftime("%Y%m%d"))
    os.makedirs(out, exist_ok=True)
    d = load(a.html)
    R, pool = d["records"], d["image_pool"]
    core = [r for r in R if r["kind"] in kinds]
    dup = collections.defaultdict(set)
    for r in core:
        ref = (r.get("image") or {}).get("ref")
        if ref:
            dup[(r["game"], ref)].add(r["name"])
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 13)
    except Exception:
        font = None
    groups = collections.defaultdict(list)
    rows = []
    for r in core:
        ref = (r.get("image") or {}).get("ref")
        fl, im = flags_for(r, pool, dup.get((r["game"], ref), set()))
        is_gif = bool(im is not None and getattr(im, "n_frames", 1) > 1)
        rows.append({"game": r["game"], "kind": r["kind"], "id": r["id"], "name": r["name"],
                     "label": (r.get("image") or {}).get("label", ""), "gif": int(is_gif),
                     "flags": ";".join(fl), "leader_verdict": "", "leader_note": ""})
        if im is not None:
            groups[(r["game"], r["kind"])].append((r, im, fl, is_gif))
    with open(os.path.join(out, "ledger.csv"), "w", encoding="utf-8-sig", newline="") as fp:
        w = csv.DictWriter(fp, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    random.seed(7)
    W, H, cols = 200, 230, 6
    for (game, kind), items in sorted(groups.items()):
        # 有旗标的优先进样，再随机补齐
        flagged = [x for x in items if x[2]]
        rest = [x for x in items if not x[2]]
        pick = flagged[: a.per] + random.sample(rest, max(0, min(len(rest), a.per - len(flagged[: a.per]))))
        cells = []
        for r, im, fl, is_gif in pick:
            if is_gif:
                n = im.n_frames
                for i, tag in ((0, "首帧"), (n // 2, "中帧")):
                    im.seek(i); cells.append((r, flat(im), fl, tag))
            else:
                im.seek(0) if hasattr(im, "seek") else None
                cells.append((r, flat(im), fl, "静态"))
        rws = (len(cells) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * W, max(1, rws) * H), "white")
        dr = ImageDraw.Draw(sheet)
        for i, (r, t, fl, tag) in enumerate(cells):
            t.thumbnail((W - 6, H - 62))
            x, y = (i % cols) * W, (i // cols) * H
            sheet.paste(t, (x + 3, y + 3))
            dr.text((x + 3, y + H - 58), f"{r['name'][:13]}", fill="black", font=font)
            dr.text((x + 3, y + H - 42), f"{tag}|{(r.get('image') or {}).get('label','')[:10]}", fill="blue", font=font)
            if fl:
                dr.text((x + 3, y + H - 26), ";".join(fl)[:16], fill="red", font=font)
        safe = f"sheet_{game}_{kind}".replace("&", "and").replace(" ", "_").replace("/", "_")
        sheet.save(os.path.join(out, safe + ".png"))
    c = collections.defaultdict(lambda: collections.Counter())
    for x in rows:
        k = (x["game"], x["kind"]); c[k]["总"] += 1
        c[k]["有图"] += 0 if "无图" in x["flags"] else 1
        c[k]["GIF"] += x["gif"]
        c[k]["旗标"] += 1 if x["flags"] and "无图" not in x["flags"] else 0
    with open(os.path.join(out, "summary.md"), "w", encoding="utf-8") as fp:
        fp.write("| 游戏 | 类型 | 总 | 有图 | GIF | 有旗标 |\n|---|---|---:|---:|---:|---:|\n")
        for k in sorted(c):
            v = c[k]; fp.write(f"| {k[0]} | {k[1]} | {v['总']} | {v['有图']} | {v['GIF']} | {v['旗标']} |\n")
    print("out:", out, "groups:", len(groups), "records:", len(rows))


if __name__ == "__main__":
    main()
