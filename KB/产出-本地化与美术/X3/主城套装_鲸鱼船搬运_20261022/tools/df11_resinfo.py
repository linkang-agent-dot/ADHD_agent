import io, bisect
P = r"D:\tmp_whale\stage\client\Assets\Editor\Config\tableResInfo.txt"
raw = io.open(P, encoding="ascii", newline="").read()
nl = "\r\n" if "\r\n" in raw else "\n"
L = raw.split(nl); tail = L[-1] == ""
if tail: L.pop()
new = ["DK_Ship_JuneSuit2025_All", "DK_Ship_JuneSuit2025_L1", "DK_Ship_JuneSuit2025_L2"] + \
      ["DK_icon_ship_suit_whale2025_" + k for k in ("cannon", "effect", "skin1", "skin2", "suit", "wing")]
for n in new:
    assert n not in L
    i = bisect.bisect_left(L, n)  # 文件按字节序排序
    print(n, "after", L[i - 1], "| before", L[i] if i < len(L) else None)
    L.insert(i, n)
io.open(P, "w", encoding="ascii", newline="").write(nl.join(L) + (nl if tail else ""))
