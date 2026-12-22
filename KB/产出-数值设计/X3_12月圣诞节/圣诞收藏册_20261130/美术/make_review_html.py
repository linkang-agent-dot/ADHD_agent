# 生成单文件自包含审阅页（所有图 base64 内嵌）
import base64, sys, io
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from xmas_cardbook_text import CARDS, GROUP_NAMES, BOOK_NAME
H = Path(__file__).parent
STARS = [[3]*9, [3]*8+[4], [3]*7+[4, 4], [3]*6+[4]*3, [3, 3, 4, 4, 4, 4, 5, 5, 6], [4, 4, 4, 5, 5, 5, 5, 6, 6]]
QC = {3: "#4a8fe0", 4: "#a35ce0", 5: "#f0a030", 6: "#e04848"}
def b64(p): return ("data:image/jpeg;base64," if str(p).endswith(".jpg") else "data:image/png;base64,") + base64.b64encode(Path(p).read_bytes()).decode()
def tile(img, cap, sub="", color="#666", big=False):
    w = 200 if big else 132
    return f'<figure class="t"><div class="img" style="border-color:{color}"><img src="{b64(img)}" style="max-width:{w}px"></div><figcaption><b>{cap}</b><span>{sub}</span></figcaption></figure>'
parts = []
for g in range(6):
    tiles = "".join(tile(H/f"out/img_card_v2_xmas_c{g+1}_{i+1}.png", f"{g+1}-{i+1} {CARDS[g*9+i][0]}", f"{STARS[g][i]}★ · 卡号 {11233201+g*100+i}", QC[STARS[g][i]]) for i in range(9))
    cov = ["feast", "workshop", "fireside", "market", "winter", "hunt"][g]
    parts.append(f'<section><h2>第{g+1}章 · {GROUP_NAMES[g][0]} <small>章号 {11071023+g}</small></h2><div class="row">{tile(H/f"out/img_card_v2_theme_xmas_{cov}.png", "章封面", f"DK_img_card_v2_theme_xmas_{cov}", "#888", True)}</div><div class="grid">{tiles}</div></section>')
misc = "".join([tile(H/f"out/img_card_v2_pack_xmas_t{k}.png", n, f"道具 {i}", c) for k, n, i, c in [(1, "圣诞鉴藏宝箱·蓝", 230021, QC[3]), (2, "圣诞鉴藏宝箱·紫", 230022, QC[4]), (3, "圣诞鉴藏宝箱·橙", 230025, QC[5]), (4, "圣诞鉴藏宝箱·红", 230026, QC[6])]]
               + [tile(H/"out/img_card_v2_xmas_star_coin.png", "圣诞鉴赏星", "道具 230024")])
book = "".join([tile(H/"out/img_card_v2_xmas_emblem.png", "册徽", "512×512 DisplayKey/1", big=True), tile(H/"out/img_card_v2_xmas_cover.png", "册封面", "376×480 DisplayKey3", big=True), tile(H/"out/img_card_v2_xmas_header.png", "奖励区底板", "1041×282 DisplayKey2", big=True)])
grand = "".join([tile(H/"nameplate/build/NP_334_self.png", "铭牌 self", "聊天·自己"), tile(H/"nameplate/build/NP_334_other.png", "铭牌 other", "聊天·他人"), tile(H/"nameplate/build/NP_334_map.png", "铭牌 map", "大地图"),
                 tile(H/"out/icon_global_festivaltitle_xmas.png", "铭牌道具图标", "道具 82062 / 称号 334"), tile(H/"furniture3d/icon_jiaju_frost_sleigh_throne.png", "永冬雪橇王座 图标", "家具 31001111 / 道具 151111（新 3D 模型渲染）")])
mock = "".join([f'<img class="wide" src="{b64(H/p)}">' for p in ["nameplate/build/_模拟_聊天_self.png", "nameplate/build/_模拟_大地图_map.png"]])
cmp_ = f'<img class="wide" src="{b64(H/"_bf_ref_sheet.png")}">'
html = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>圣诞收藏册美术总览</title>
<style>:root{{--bg:#16131a;--fg:#eee;--mut:#a9a3b0;--card:#221d27}}body{{margin:0;background:var(--bg);color:var(--fg);font:14px/1.5 system-ui,"Microsoft YaHei",sans-serif}}
main{{max-width:1240px;margin:auto;padding:16px}}h1{{font-size:22px}}h2{{font-size:17px;margin:28px 0 8px}}small{{color:var(--mut);font-weight:400}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px}}.row{{display:flex;flex-wrap:wrap;gap:10px}}
.t{{margin:0;background:var(--card);border-radius:8px;padding:8px;text-align:center}}.img{{border-bottom:3px solid;padding-bottom:6px;background:repeating-conic-gradient(#2b2531 0 25%,#241f29 0 50%) 0 0/16px 16px;border-radius:6px}}
.img img{{width:100%;height:auto;display:block;margin:auto}}figcaption b{{display:block;font-size:13px}}figcaption span{{color:var(--mut);font-size:12px}}.wide{{max-width:100%;display:block;margin:8px 0;border-radius:6px}}
.note{{color:var(--mut)}}</style></head><body><main>
<h1>X3 圣诞收藏册「{BOOK_NAME[0]}」美术总览 <small>册 1081003 · 11-30 · GRFal(gemini) · 风格锚=黑五现役卡面</small></h1>
<p class="note">共 54 卡 + 6 章封面 + 4 宝箱 + 鉴赏星 + 3 册图 + 铭牌 3 张 + 铭牌道具图标 + 王座图标/贴图。底纹棋盘格=透明区。卡片底边颜色=品质（蓝3★/紫4★/橙5★/红6★，5★金光、6★红光外发光由程序统一加，同黑五规则）。不满意的请直接报「章-序号」，单张重出。</p>
{''.join(parts)}
<section><h2>宝箱与货币</h2><div class="grid">{misc}</div></section>
<section><h2>册图</h2><div class="row">{book}</div></section>
<section><h2>整本大奖（替换黑五占位）</h2><div class="grid">{grand}</div><p class="note">下方：铭牌聊天/大地图套用模拟。</p>{mock}</section>
<section><h2>大奖家具：现役「黑金古王座」 vs 新「永冬雪橇王座」（3D，多角度）</h2>
<p class="note">新模型＝GRFal 概念图（gemini）→ GRFal 图生 3D（tripo_p2，2997 三角面，现役王座 2178）→ Blender 对齐现役规格（高 1.0、朝向、原点在底面中心、单张 1024 贴图、无骨骼无动画）。每行左=现役，右=新；角度依次 3/4 正面、正面、侧面、3/4 背面、家园俯视。游戏内效果需 Unity 建预制体后实机看。</p>
<div class="row">{tile(H/"furniture3d/_concept_web.jpg", "概念图（3D 输入）", "GRFal gemini", big=True)}</div>
<img class="wide" src="{b64(H/"furniture3d/_cmp_web.jpg")}"></section>
<section><h2>对照：黑五现役件（风格锚）</h2>{cmp_}</section>
</main></body></html>"""
out = H / "圣诞收藏册_美术总览_20261130.html"; out.write_text(html, encoding="utf-8"); print(out, round(out.stat().st_size / 1e6, 2), "MB")
