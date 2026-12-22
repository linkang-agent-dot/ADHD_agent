"""第 2 步（仅「悬空」立绘需要）：seedream 图生图重画底座 —— 参考原画，保留上半部，把浮空倒锥改成入海的岩岸/峭壁，
连海面一起画（seedream 没有透明参数），之后 matte_base.py 抠透明。

用法: python gen_base.py <workdir> [变体名 ...] [--dry-run]     缺省 = job.base.variants 全部；--dry-run 只打印 prompt
输出: base/<变体>.png（约 1536x2048 RGB）、base/<变体>_prompt.txt
prompt = job.base.keep（保留什么）+ 变体描述（底座怎么画）+ 固定尾句（居中、四周留海、无地平线/天空/船/字）。
模型固定 seedream（用户 2026-12-03 定：透明底也不换 gpt，改走抠图）。
"""
import argparse
import concurrent.futures as cf
import json

from _common import download, flat_urls, grfal, load_job, rpath

HEAD = ("Use the reference image: keep the exact same {subject} seen from the same high three-quarter top-down camera "
        "angle, same painterly game art style and lighting, and keep {keep} unchanged. Only change what is below the "
        "outer walls: remove the floating upside-down rock cone completely, the island is no longer floating in the air, "
        "it sits in the ocean. ")
TAIL = ("The whole island is centered and fully visible with open ocean margin on all sides; calm deep blue ocean seen "
        "from above, no horizon, no sky, no other islands, no ships, no characters, no text, no watermark.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("workdir")
    ap.add_argument("keys", nargs="*")
    ap.add_argument("--dry-run", action="store_true", help="只打印 prompt，不提交")
    a = ap.parse_args()
    wd, job = load_job(a.workdir)
    base = job["base"]
    keys = a.keys or list(base["variants"])
    for k in keys:
        if "TODO" in base["variants"].get(k, "TODO") or "TODO" in base["keep"] or "TODO" in job["prompt"]["subject"]:
            raise SystemExit(f"job.json 的 prompt.subject / base.keep / base.variants.{k} 还是 TODO，先写好")
    src = str(rpath(job["src"]["texture"]))
    out = wd / "base"

    def build(k):
        subject = job["prompt"]["subject"].replace("floating ", "")     # 要的就是"不再浮空"
        return HEAD.format(subject=subject, keep=base["keep"]) + base["variants"][k] + " " + TAIL

    if a.dry_run:
        for k in keys:
            print(f"[{k}]", build(k))
            print()
        return
    out.mkdir(exist_ok=True)

    def run(k):
        prompt = build(k)
        params = {"prompt": prompt, "model": "seedream", "num_images": 1, "aspect_ratio": "portrait_4_3",
                  "remove_background": False, "reference_images": []}
        (out / f"{k}_prompt.txt").write_text(prompt + "\n\nref: " + src + "\n", encoding="utf-8")
        j, raw = grfal("generate_image", params, files=[("reference_images", src)], sync=True, timeout=600)
        urls = flat_urls(j.get("result")) if j else []
        if not urls:
            return k, "FAIL " + raw[-400:]
        download(urls[0], out / f"{k}.png")
        return k, "OK " + urls[0]

    with cf.ThreadPoolExecutor(max(len(keys), 1)) as ex:
        for k, r in ex.map(run, keys):
            print(k, r[:220], flush=True)
    print("下一步：Read 每张 base/<变体>.png 看构图，再 matte_base.py 抠透明")


if __name__ == "__main__":
    main()
