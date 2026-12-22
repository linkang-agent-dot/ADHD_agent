r"""生成「竞品外显预览：分类 → 表现 → 案例」审查标准页（单文件自包含 HTML，图片 base64 内嵌）。
真源文字标准：KB\竞品节日限定知识库\美术资产\外显预览_审查合格标准.md
用法：python -X utf8 competitor_gallery_standard_page.py [--html <图库index.html>] [--out <html>]
案例在 SECTIONS 里改：C(游戏, 名称, 说明) 取图库记录；F(路径, 标题, 说明) 取本地文件。
"""
import argparse, base64, html, io, json, os

from PIL import Image

GALLERY = r"D:\gamelab_cache\skin_catalog_8games_20261117\demo\index.html"
OUT = r"C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\外显预览_审查标准_分类表现案例_20261119.html"
CACHE = r"D:\gamelab_cache\skin_catalog_8games_20261117"
X3REF = r"C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\审查接触表\X3基准" + "\\"
DW = CACHE + r"\dark_war_survival\march_motion\diagnostic_gifs" + "\\"


def load(p):
    s = open(p, encoding="utf-8").read()
    t = 'id="resource-data">'
    a = s.find(t) + len(t)
    return json.loads(s[a:s.find("</script>", a)])


def gif_uri(im, step=1, size=320):
    fr, du = [], []
    for i in range(0, im.n_frames, step):
        im.seek(i)
        f = flat(im); f.thumbnail((size, size))
        fr.append(f.convert("P", palette=Image.ADAPTIVE))
        du.append(im.info.get("duration", 83) * step)
    b = io.BytesIO()
    fr[0].save(b, "GIF", save_all=True, append_images=fr[1:], duration=du, loop=0)
    return "data:image/gif;base64," + base64.b64encode(b.getvalue()).decode()


def flat(im, bg=(42, 42, 40)):
    """透明底先铺到深灰底上再转 RGB；直接 convert("RGB") 会把透明像素里的残留颜色露出来（11-19 踩坑）。"""
    if im.mode in ("RGBA", "LA", "P"):
        x = im.convert("RGBA"); b = Image.new("RGBA", x.size, bg + (255,)); b.alpha_composite(x)
        return b.convert("RGB")
    return im.convert("RGB")


def img_uri(im, size=480):
    im = flat(im); im.thumbnail((size, size))
    b = io.BytesIO(); im.save(b, "PNG")
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--html", default=GALLERY)
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    d = load(a.html)
    R, pool = d["records"], d["image_pool"]

    def C(game, name, why, kind=None):
        for r in R:
            ref = (r.get("image") or {}).get("ref")
            if r["game"] == game and r["name"] == name and (kind is None or r["kind"] == kind) and ref in pool:
                im = Image.open(io.BytesIO(base64.b64decode(pool[ref]["data_uri"].split(",", 1)[1])))
                u = gif_uri(im, 2) if getattr(im, "n_frames", 1) > 1 else img_uri(im)
                return (u, f"{game} · {name}", why)
        raise SystemExit(f"图库里找不到: {game} {name}")

    def F(p, cap, why):
        im = Image.open(p)
        u = gif_uri(im) if getattr(im, "n_frames", 1) > 1 else img_uri(im)
        return (u, cap, why)

    S = [
        ("A", "主城皮肤", "大地图上看到的城（斜俯视）", [
            ("A1", "无动态 → 斜俯视静态图", "判定：扫 prefab 没有粒子、动画、Timeline、Spine。表现：大地图视角的静态图，整座城能认出是什么就行。", "ok", [
                F(X3REF + "X3_主城_christmas.png", "★X3 基准 · Homeland_christmas", "自家现役：45° 斜俯视、整岛带底座、纯色底"),
                F(X3REF + "X3_主城_halloween.png", "★X3 基准 · Homeland_halloween", "同一机位，主体完整，边缘干净"),
                F(X3REF + "X3_主城_sirens_song.png", "★X3 基准 · Homeland_Siren's Song", "同一机位"),
                C("P&S", "海洋之心", "竞品里对得上 X3 基准的：斜俯视、整座城加地块、背景统一（用户认可 P&S）"),
                C("Last War", "冰雪庆典", "竞品对得上基准：斜俯视，完整，透明底（用户 11-19 复看确认）"),
                C("Dark War", "心语舞者", "竞品对得上基准：完整，透明底（用户 11-19 复看确认）"),
                C("Last Z", "心动巧狐（永久）", "竞品对得上基准：造型类似 X3 蛋糕岛（用户 11-19 复看确认）"),
                C("Top Force", "浮空要塞", "竞品对得上基准：斜俯视，完整，边缘干净（用户 11-19 复看确认）")],
             "判法：拿竞品图和 ★X3 基准并排看，机位、完整度、背景三项都对得上才算过。has_dynamic 扫出有动态的，要升到 A2。"),
            ("A2", "有动态 → 原资源动态 GIF（完整周期）", "判定：prefab 里有粒子、动画、Timeline 或 Spine。表现：用原资源在世界相机下渲染，录一个完整周期，整段看下来能认出是什么。", "ok", [
                C("Last Asylum", "黑鸦堡垒", "原 world prefab + Timeline，128 帧完整周期"),
                C("Last Asylum", "惊魂号", "前几帧只有传送门，但整段看得出是幽灵船（用户确认合格）"),
                C("Last Asylum", "幻想之城", "36 个原粒子，完整周期 10 秒")],
             "页面里的 GIF 隔帧缩到 320px，原件是 2048² / 12fps。"),
            ("A✗", "反例", "以下表现都不合格。", "bad", [
                C("Last Asylum", "白兔茶会", "G2：整屏手机截图当封面，城只占一小块"),
                C("Last War", "制作中", "G2：礼盒占位图，不是外观"),
                C("Top Force", "远古之树", "G5：模型缺件，树只渲染出一半")
            ], "11-19 撤回：之前列进反例的 Last War 冰雪庆典、Dark War 心语舞者、Last Z 心动巧狐、Top Force 浮空要塞，所谓「背景不干净 / 锯齿」，是标准页自己渲染透明底时出的 bug（透明像素里的残留颜色露了出来），原图没有问题。修好后这 4 张的复判放在 A1 下方。")]),
        ("B", "行军皮肤", "大地图上的行军单位（斜俯视，朝行进方向）", [
            ("B0", "★X3 基准：船只装扮里看到的行军", "X3 的行军皮肤是船：在海面上斜俯视，船体完整，带水面和航行动态。竞品的行军皮肤要做成同等的玩家视角。", "ok", [
                F(X3REF + "X3_行军_至尊赤鲸预览.png", "★X3 基准 · 至尊赤鲸潜航号", "实机预览：海面斜俯视，船体完整（截图里裁出的模型区域；GIF 待录）"),
                F(X3REF + "X3_行军_高级船体.png", "★X3 基准 · 深海鲸歌 高级船体", "实机预览：同一视角")],
             "这里放的是实机截图裁出来的，X3 自家行军的 GIF 还没录。"),
            ("B1", "全部 → 行进中 GIF（一个完整移动周期）", "判定：行军皮肤都是动态的（用户 11-19：「不可能没有动态的」），不分档，一律按这条做。表现：原资源渲染大地图上行进中的状态，完整主体加一个完整移动周期。", "ok", [
                F(DW + "WorldTroopSkin_Dva02_原始walk_诊断.gif", "Dark War · Dva02（walk 诊断件）", "原 walk 动画 18 帧，螺旋桨在转"),
                F(DW + "WorldTroopSkin_Jingche_原始walk_诊断.gif", "Dark War · 警车（walk 诊断件）", "原 walk 动画 12 帧")],
             "只有 2 个，而且都是没上线的诊断件，还缺 1 个正式案例。网页上现有的行军静态模型图（例如 Dark War 雪原猎手、喵喵飞艇）都要升级成这种 GIF。"),
            ("B2", "2D 游戏 → 大地图上的原 sprite 序列帧 GIF", "判定：游戏是 2D 的，行军在大地图上就是 sprite。表现：用大地图用的那份 sprite 序列帧，同样出行进中的 GIF。", "gap", [],
             "还没有已核实的案例：P&S 现在网页上的是选择界面的图标（见反例），要先找到大地图用的 sprite。"),
            ("B✗", "反例", "以下表现都不合格。", "bad", [
                C("P&S", "兔女宅急送", "G2：选择界面的图标（蓝箭头底），不是大地图上的行军"),
                C("P&S", "哥斯拉", "G2：同上"),
                C("Dark War", "复仇", "G3：和「正义执行者」用的是同一张图，绑定待核")], None)]),
        ("C", "行军特效", "挂在行军上的拖尾、光环、脚下特效", [
            ("C0", "★X3 基准：航行特效挂在船上", "X3 的行军特效就是航迹：挂在船上，在海面上展示。", "ok", [
                F(X3REF + "X3_航迹_普通航迹.png", "★X3 基准 · 普通航迹", "实机「航行特效」页：特效挂在默认船上展示（截图；GIF 待录）")],
             "目前只有 1 张 X3 基准，而且是静态截图，GIF 要另外录。"),
            ("C1", "默认 → 挂在默认行军单位上、移动中的 GIF", "判定：特效几乎都是动态的，默认就按这条做。表现：用游戏默认行军模型挂上这条特效，在移动中录完整周期，要看得出拖尾的方向和长度。", "gap", [],
             "目前 0 个合格案例：库里没有一条是挂在行军单位上展示的，要先做出第一批样例。"),
            ("C✗", "反例", "以下表现都不合格。", "bad", [
                C("P&S", "星之轨迹", "C-构图：图标级的图，没挂在行军上", kind="行军拖尾"),
                C("P&S", "双人同行", "C-构图：同上，图标级的图", kind="行军拖尾")],
             "主城特效（例如 LA、Top Force 地上的光圈和火焰）不属于行军特效，不要混进这一类。")]),
    ]
    css = """
:root{--bg:#f6f5f1;--fg:#1d1d1b;--mut:#6b6a64;--card:#fff;--line:#e3e1da;--ok:#1f7a4d;--okbg:#e6f3ec;--bad:#b3261e;--badbg:#fbeceb;--gap:#8a5a00;--gapbg:#fdf3dc}
@media (prefers-color-scheme:dark){:root{--bg:#161614;--fg:#ecebe6;--mut:#9d9c95;--card:#21211e;--line:#34332f;--okbg:#17301f;--badbg:#3a1a18;--gapbg:#3a2e12;--ok:#5cc28c;--bad:#f08a80;--gap:#e0b44a}}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 "Microsoft YaHei",system-ui,sans-serif}
main{max-width:1180px;margin:0 auto;padding:24px 16px 60px}
h1{font-size:26px;margin:0 0 6px}.lead{color:var(--mut);margin:0 0 20px}
.rule{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 18px;margin-bottom:20px}.rule b{font-size:17px}
h2{font-size:21px;margin:34px 0 4px;padding-top:10px;border-top:2px solid var(--fg)}h2 small{font-weight:400;color:var(--mut);font-size:14px;margin-left:8px}
.rep{margin:18px 0 8px;border-radius:10px;padding:14px 16px;border:1px solid var(--line);background:var(--card)}
.rep h3{margin:0 0 4px;font-size:16px}.tag{display:inline-block;font-size:12px;padding:1px 8px;border-radius:99px;margin-right:8px;vertical-align:2px}
.ok{border-left:4px solid var(--ok)}.ok .tag{background:var(--okbg);color:var(--ok)}
.bad{border-left:4px solid var(--bad)}.bad .tag{background:var(--badbg);color:var(--bad)}
.gap{border-left:4px solid var(--gap)}.gap .tag{background:var(--gapbg);color:var(--gap)}
.judge{color:var(--mut);margin:0 0 10px;font-size:14px}
.cases{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px}
figure{margin:0;background:var(--bg);border:1px solid var(--line);border-radius:8px;overflow:hidden}
figure .im{height:220px;display:flex;align-items:center;justify-content:center;background:#2a2a28}
figure img{max-width:100%;max-height:220px}
figcaption{padding:8px 10px;font-size:13px}figcaption b{display:block;font-size:14px}
.note{margin:10px 0 0;font-size:13px;color:var(--gap)}
.tw{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:14px;margin:6px 0 0}td,th{border:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}th{background:var(--card)}
"""
    o = [f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>外显预览审查标准</title><style>{css}</style></head><body><main>',
         "<h1>竞品外显预览：分类 → 表现 → 案例</h1>",
         "<p class=\"lead\">leader 验收用。★ = X3 自家资源当基准（用户 11-19：拿 X3/P2 对应资源的表现当案例），竞品图要和 ★ 并排对得上才算合格。先判它属于哪一类，再判该用哪种表现，每种表现附约 3 个案例作证。文字真源：KB\\竞品节日限定知识库\\美术资产\\外显预览_审查合格标准.md · 2026-11-19</p>",
         "<div class=\"rule\"><b>最高判据：用玩家的视角看，整体能不能认出这是个什么外观。</b><br>GIF 就看完一个周期：完整主体出现过、完整表现都录到了，就合格。能认出来就过；占比、首帧、居中只当参考。<br>通用底线：G1 玩家视角 · G2 不能是截图、图标或占位图 · G3 名字和图对得上 · G4 扫 prefab 判断有没有动态，有动态才出 GIF · G5 不能缺件、不能有粉材质、不能糊到认不出 · G6 背景干净：透明底或统一纯色，不能留天空、地形、色块、白边或抠图残留。</div>",
         '<div class="tw"><table><tr><th>分类</th><th>判定</th><th>该用的表现</th><th>案例数</th></tr>']
    for cid, cn, cd, reps in S:
        for rid, rn, judge, st, cases, note in reps:
            if st == "bad":
                continue
            j = judge.split("表现：")[0].replace("判定：", "")
            o.append(f"<tr><td>{cid} {cn}</td><td>{html.escape(j)}</td><td>{rid} {html.escape(rn.split('→')[-1].strip())}</td><td>{len(cases)}{' ❗缺' if len(cases) < 3 else ''}</td></tr>")
    o.append("</table></div>")
    for cid, cn, cd, reps in S:
        o.append(f"<h2>{cid} {cn}<small>{cd}</small></h2>")
        for rid, rn, judge, st, cases, note in reps:
            t = {"ok": "合格表现", "bad": "反例", "gap": "缺案例"}[st]
            o.append(f'<section class="rep {st}"><h3><span class="tag">{t}</span>{rid} {html.escape(rn)}</h3><p class="judge">{html.escape(judge)}</p><div class="cases">')
            for u, cap, why in cases:
                o.append(f'<figure><div class="im"><img src="{u}" alt="{html.escape(cap)}"></div><figcaption><b>{html.escape(cap)}</b>{html.escape(why)}</figcaption></figure>')
            o.append("</div>" + (f'<p class="note">{html.escape(note)}</p>' if note else "") + "</section>")
    o.append("</main></body></html>")
    open(a.out, "w", encoding="utf-8").write("".join(o))
    print(a.out, round(os.path.getsize(a.out) / 1e6, 2), "MB")


if __name__ == "__main__":
    main()
