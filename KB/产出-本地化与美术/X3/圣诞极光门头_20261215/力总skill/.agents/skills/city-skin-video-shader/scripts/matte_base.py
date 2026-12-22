"""第 2 步：grfal remove_background 把重画底座抠成透明，并垫到游戏海面样片上出自查图。

用法: python matte_base.py <workdir> <变体> [<变体> ...]
输出: base/<变体>_rgba.png（RGBA）、base/_check_<变体>_onsea.png（600x800，垫真实海色）、base/_check_<变体>_alpha.png
挑图看 onsea 图：岩脚是否连着海面（抠掉海水后岩脚下散落的孤立礁石会让岛重新"悬空"）、浪花边缘是否破碎。
"""
import argparse
import concurrent.futures as cf
import struct

import numpy as np
from PIL import Image

from _common import download, flat_urls, grfal, load_job, sea_patch


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("workdir")
    ap.add_argument("keys", nargs="+")
    a = ap.parse_args()
    wd, _ = load_job(a.workdir)
    d = wd / "base"

    def run(k):
        src = d / f"{k}.png"
        j, raw = grfal("remove_background", {"image_paths": [], "add_edge": False, "keep_shadow": False},
                       files=[("image_paths", str(src))], sync=True, timeout=600)
        urls = flat_urls(j.get("result")) if j else []     # 结果是嵌套列表 [[url], null]
        if not urls:
            return k, "FAIL " + raw[-400:]
        p = download(urls[0], d / f"{k}_rgba.png")
        ct = struct.unpack(">IIBB", p.read_bytes()[16:26])[3]
        im = Image.open(p).convert("RGBA")
        al = np.asarray(im)[..., 3]
        sea = sea_patch().resize(im.size, Image.BICUBIC).convert("RGBA")
        Image.alpha_composite(sea, im).convert("RGB").resize((600, round(600 * im.height / im.width)),
                                                             Image.LANCZOS).save(d / f"_check_{k}_onsea.png")
        Image.fromarray(al).resize((300, round(300 * im.height / im.width))).save(d / f"_check_{k}_alpha.png")
        return k, (f"OK colorType={ct} 全透明 {(al == 0).mean():.1%} 半透明 {((al > 0) & (al < 255)).mean():.1%} "
                   f"不透明 {(al == 255).mean():.1%}")

    with cf.ThreadPoolExecutor(len(a.keys)) as ex:
        for k, r in ex.map(run, a.keys):
            print(k, r, flush=True)
    print("下一步：Read 每张 base/_check_<变体>_onsea.png 挑一张，再 fit_base.py <workdir> <变体>")


if __name__ == "__main__":
    main()
