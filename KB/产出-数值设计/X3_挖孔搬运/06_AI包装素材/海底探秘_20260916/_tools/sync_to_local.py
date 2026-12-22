# -*- coding: utf-8 -*-
"""把导表产物同步到本地服 + 客户端，供真机验证。

背景（见 memory reference_x3_local_config_verify_chain）：
X3 本地有三份 ProtoGen，**服务端那两份是实体不是软链**，改了配置只同步一处会出现
「改了没变化」。本脚本一次同步到位，并打印前后 MD5 便于确认真的换了。

同步内容：
- `temp_dev/ProtoGen/*.bytes`          → 表数据
- `temp_dev/ProtoGen/i18n/*.bytes`     → 16 语文案
- `temp_dev/ProtoGen/AllTableDataMd5.txt` → 校验清单（服务端 reload 要读）

用法：
    python sync_to_local.py --dry
    python sync_to_local.py                    # 只同步挖孔相关 + i18n（默认，最小影响面）
    python sync_to_local.py --all              # 全量同步
"""
import argparse
import filecmp
import glob
import hashlib
import os
import shutil
import sys

for _s in ("stdout", "stderr"):
    try:
        getattr(sys, _s).reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

SRC = r"C:\X3\gdconfig-digocean\temp_dev\ProtoGen"
DSTS = [
    r"C:\x3-project\client\Assets\Res\Config\ProtoGen",
    r"C:\x3-project\server\GameServer\bin\Debug\net8.0\Assets\Res\Config\ProtoGen",
    # ☠ 第三份！本地服真正读的是这里（memory reference_x3_local_config_verify_chain
    # 「三份 ProtoGen，服务端两份是实体非软链」）。漏了它 = 改完配置「没反应」，
    # 而且极难发现：另两份看着都已更新，reload 也报成功。
    r"C:\x3-project\server\Resource\Assets\Res\Config\ProtoGen",
]
# 默认只同步挖孔相关表 + 全部 i18n（i18n 是整包，必须整体换）
DEFAULT_TABLES = ["ActvDigKeys", "ActvDigKeysHangUp", "ActvDigKeysLevel",
                  "ActvDigKeysTreasure", "Item", "ActvOnline", "RuleTips",
                  # 图鉴收集里程碑走 CActvTask（PreTrace 那颗雷就在这张表）
                  "ActvTask"]


def md5(p):
    try:
        return hashlib.md5(open(p, "rb").read()).hexdigest()[:10]
    except Exception:
        return "-"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--all", action="store_true", help="全量同步（默认只同步挖孔相关表+i18n）")
    a = ap.parse_args()

    if not os.path.isdir(SRC):
        print("导表产物不存在，先跑 ExportTable.py:", SRC)
        return 1

    jobs = []
    # 表 bytes
    for f in sorted(glob.glob(os.path.join(SRC, "*.bytes"))):
        name = os.path.basename(f)
        if not a.all and os.path.splitext(name)[0] not in DEFAULT_TABLES:
            continue
        jobs.append(("table", f, name))
    # i18n 整包
    for f in sorted(glob.glob(os.path.join(SRC, "i18n", "*"))):
        if os.path.isfile(f):
            jobs.append(("i18n", f, os.path.join("i18n", os.path.basename(f))))
    # MD5 清单
    md5f = os.path.join(SRC, "AllTableDataMd5.txt")
    if os.path.exists(md5f):
        jobs.append(("md5", md5f, "AllTableDataMd5.txt"))

    print("同步 %d 个文件 × %d 个目标" % (len(jobs), len(DSTS)))
    changed = same = 0
    for kind, src, rel in jobs:
        for dst_root in DSTS:
            dst = os.path.join(dst_root, rel)
            if os.path.exists(dst) and filecmp.cmp(src, dst, shallow=False):
                same += 1
                continue
            if a.dry:
                print("  [变] %-34s %s -> %s" % (rel, md5(dst), md5(src)))
            else:
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(src, dst)
            changed += 1
    print("%s：需更新 %d，已一致 %d" % ("预演" if a.dry else "已同步", changed, same))
    if not a.dry and changed:
        print("\n⚠️ 服务端需要 ReloadGameServer 才生效（新表不用重启服）")
        print("   客户端 Unity 需要重新导入/重启 Editor 让 bytes 生效")
    return 0


if __name__ == "__main__":
    sys.exit(main())
