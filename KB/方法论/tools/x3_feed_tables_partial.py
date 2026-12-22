"""只把指定的几张表（含 i18n）从本地导表产物喂进本地服 4 份 ProtoGen，并只改 AllTableDataMd5.txt 对应行。

用途：本地服是「WIP + 某分支」整合快照，别的表有在途改动不能被 --feed 整批覆盖时，按表精准喂。
用法：
  python x3_feed_tables_partial.py --src <gdconfig>/temp_dev/ProtoGen --tables ActvWineCupLevel HeroSkin Item Reward --i18n [--dry-run]
  --i18n  连 src 下 i18n/*.bytes 全部一起喂
产出：每份目标先备份到 %TEMP%/x3_protogen_bak/partial_<时间>/，再拷文件 + md5 自证 + 改清单行。
喂完：python x3_gm.py --sid <sid> "!gm ReloadGameServer"，日志须点名这些表且 N tables reloaded；客户端退出 Play 再进。
来源：2026-10-16 猜酒杯窖藏蜕变本地验（memory reference_x3_local_server_truth 10-16 节）。
"""
import argparse
import hashlib
import io
import os
import shutil
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")
REPO = r"C:\x3-project"
TARGETS = {"client": REPO + r"\client\Assets\Res\Config\ProtoGen"}
for _s in ("GameServer", "MapServer", "CenterServer"):
    TARGETS[_s] = REPO + "\\server\\" + _s + r"\bin\Debug\net8.0\Assets\Res\Config\ProtoGen"
MD5 = "AllTableDataMd5.txt"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="导表产物 ProtoGen 目录（含 AllTableDataMd5.txt）")
    ap.add_argument("--tables", nargs="*", default=[], help="表名，不带 .bytes")
    ap.add_argument("--i18n", action="store_true", help="连 i18n/*.bytes 一起喂")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    names = [t + ".bytes" for t in a.tables]
    if a.i18n:
        names += ["i18n\\" + f for f in sorted(os.listdir(os.path.join(a.src, "i18n"))) if f.endswith(".bytes")]
    if not names:
        sys.exit("没给 --tables 也没给 --i18n")

    srcmd5 = {}
    for line in io.open(os.path.join(a.src, MD5), encoding="utf-8"):
        if " : " in line:
            k, v = line.rstrip("\r\n").split(" : ", 1)
            srcmd5[k] = v
    miss = [n for n in names if n not in srcmd5]
    if miss:
        sys.exit("源清单里没有：%s" % miss)

    bak = os.path.join(os.environ.get("TEMP", "."), "x3_protogen_bak", "partial_" + time.strftime("%Y%m%d_%H%M%S"))
    for tag, t in TARGETS.items():
        if not os.path.isdir(t):
            print(tag, "目录不存在，跳过", t)
            continue
        if a.dry_run:
            print(tag, "将喂", len(names), "个文件")
            continue
        tb = os.path.join(bak, tag)
        os.makedirs(os.path.join(tb, "i18n"), exist_ok=True)
        for n in names + [MD5]:
            p = os.path.join(t, n)
            if os.path.exists(p):
                shutil.copy2(p, os.path.join(tb, n))
        for n in names:
            dst = os.path.join(t, n)
            shutil.copyfile(os.path.join(a.src, n), dst)
            if hashlib.md5(open(dst, "rb").read()).hexdigest() != srcmd5[n]:
                sys.exit("md5 自证失败：%s %s" % (tag, n))
        mp = os.path.join(t, MD5)
        raw = open(mp, "rb").read().decode("utf-8")
        nl = "\r\n" if "\r\n" in raw else "\n"
        lines = raw.split(nl)
        ch = 0
        for i, line in enumerate(lines):
            if " : " in line:
                k = line.split(" : ", 1)[0]
                if k in srcmd5 and k in names and line != k + " : " + srcmd5[k]:
                    lines[i] = k + " : " + srcmd5[k]
                    ch += 1
        open(mp, "wb").write(nl.join(lines).encode("utf-8"))
        print(tag, "喂了", len(names), "个，清单改", ch, "行")
    if not a.dry_run:
        print("备份：", bak)


if __name__ == "__main__":
    main()
