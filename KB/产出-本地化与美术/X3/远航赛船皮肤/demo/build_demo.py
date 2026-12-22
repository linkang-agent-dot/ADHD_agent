import base64, json, pathlib, sys
KB = pathlib.Path(r"C:/ADHD_agent/KB/产出-本地化与美术/X3/远航赛船皮肤")
S = pathlib.Path(r"C:/x3-project/client/Assets/Res/UI/Spirits/ActvGuildRegatta")
def b64(p): return "data:image/png;base64," + base64.b64encode(pathlib.Path(p).read_bytes()).decode()
imgs = {"halloween": [b64(S/f"img_regatta_ship_stage_{i}.png") for i in (1,2,3,4)]}
for k in ("xmas","cny","val"):
    imgs[k] = [b64(KB/k/f"ship_{k}_{i}.png") for i in (1,2,3)]
lane = b64(S/"img_regatta_lane_strip.png")
tpl = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
out = tpl.replace("__IMGS__", json.dumps(imgs)).replace("__LANE__", lane)
pathlib.Path(sys.argv[2]).write_text(out, encoding="utf-8")
print(len(out)//1024, "KB")
