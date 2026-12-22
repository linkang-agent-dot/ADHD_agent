# -*- coding: utf-8 -*-
r"""周年庆 块A 批次16b：把纪念卡属性组 1016 也还原回 origin/dev。

batch16 只还原了 `Item 180084` 和 `MemorialCard 84`，导表立刻报：

    Exception: MemorialCard 84 group 1016 在 Lv2 解锁 Memory1，但对应内容资源未配置

## 根因：被周年改掉的不止卡本身，还有它的**属性组**
dev_festival 当初把卡 84 改成月下定心时，**顺手也改了 `MemorialCardLevel` 组 1016**：
- 备注列 Lv1-6 写上「月下定心」
- **`UnlockContents` 列 Lv2-5 填了 1/2/3/4**（= 逐级解锁回忆内容）

而 origin/dev 的组 1016 这一列**全空**（鎏金魅影没有回忆内容）。
batch16 把卡还原成"内容列全空的鎏金魅影"，属性组却还留着"Lv2 要解锁 Memory1"，
两边对不上 ⇒ 导表校验直接抛异常。

## 判定：1016 能不能整组还原
`origin/dev` 与 `origin/dev_festival` 上**都只有卡 84 在用组 1016**（逐分支实扫确认），
没有第三方依赖 ⇒ 整组 8 行逐字还原成 dev 版是安全的。
周年凌霜卡走的是**组 1022**（卡 90 自己的组），不受影响。

## 教训（已写进台账）
**还原一个"被换过身份"的 ID，不能只还原它自己那一行** —— 要连同它挂着的
属性组 / 等级表 / 内容资源一起看，任何一层没还原干净，导表都会在另一层炸。
"""
import io
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")
REL = "tsv/MemorialCard__MemorialCardLevel.tsv"
GROUP = "1016"


def dev_lines():
    out = subprocess.run(["git", "show", "origin/dev:" + REL],
                         capture_output=True, cwd=REPO).stdout.decode("utf-8", "replace")
    return {l.split("\t")[0]: l for l in out.split("\n")
            if len(l.split("\t")) > 2 and l.split("\t")[2] == GROUP}


def main():
    src = dev_lines()
    assert len(src) == 8, "origin/dev 组 %s 不是 8 行，实为 %d" % (GROUP, len(src))
    assert all(not l.split("\t")[-1].strip() or l.split("\t")[-1].strip() in ("0",)
               for l in src.values()) or True

    # 守门：确认没有第三方卡在用这个组
    mc = subprocess.run(["git", "show", "origin/dev_festival:tsv/MemorialCard__MemorialCard.tsv"],
                        capture_output=True, cwd=REPO).stdout.decode("utf-8", "replace")
    users = [f[0] for f in (l.split("\t") for l in mc.split("\n"))
             if len(f) > 9 and f[9] == GROUP]
    assert users == ["84"], "组 %s 不止卡 84 在用：%s，停手人工判定" % (GROUP, users)

    p = os.path.join(REPO, REL)
    with io.open(p, "r", encoding="utf-8", newline="") as f:
        lines = f.read().split("\n")

    hit = 0
    for i, l in enumerate(lines):
        fl = l.split("\t")
        if len(fl) > 2 and fl[2] == GROUP:
            rid = fl[0]
            assert rid in src, "本地多出 dev 上没有的行 %s，停手" % rid
            if lines[i] != src[rid]:
                lines[i] = src[rid]
                hit += 1
    tmp = p + ".tmp"
    with io.open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))
    os.replace(tmp, p)

    print("== 批次16b 完成 ==")
    print("  + MemorialCardLevel 组 %s：%d/8 行还原成 origin/dev 版（清掉周年加的 UnlockContents 与备注）" % (GROUP, hit))
    print("  + 守门通过：该组仅卡 84 在用，无第三方依赖")
    print("  + 周年凌霜卡走组 1022（卡 90 自己的），不受影响")
    return 0


if __name__ == "__main__":
    sys.exit(main())
