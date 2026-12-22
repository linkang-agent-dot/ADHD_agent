#!/bin/bash
# 星璃104404 QTE 整套 + 四语嘴型 从 dev_festival 搬到 master/dev（11-16）。用法: bash port.sh master|dev
# 范围：QTE 代码 4 文件（音效压配乐 + 按语种选片/langT）按 diff 打；104404 整目录 + 104703 json/外语配音 + 9 条成片按 df tip 取；
#       Text 只搬 key 含 TXT_HeroClubQte_104404_ 的行（逐字节=df tip）。不搬：HeroClubQtePreviewPopup.cs（老虎机互动预览，节日功能）。
set -e
T=$1; WT=${WT:-/d/x3wt/xingli-kiss-long-df-20261116}; SRC=origin/dev_festival  # WT 可用环境变量指定（目标分支 .githooks 不同时另开 worktree）
cd $WT
git fetch -q origin $T dev_festival
BASE=$(git rev-parse origin/$T); DF=$(git rev-parse $SRC)
git switch -q -c feat/heroclub-qte-lang-video-$T-20261116 $BASE
F="client/Assets/Scripts/UI/Club"
git diff $BASE $DF -- $F/HeroClubQteAudio.cs $F/HeroClubQteLoader.cs $F/HeroClubQtePlayer.cs $F/HeroClubQteTimeline.cs | git apply -3 --index
git checkout $DF -- client/Assets/Res/Audio/HeroClubQte/104404 client/Assets/Res/Audio/HeroClubQte/104404.meta 2>/dev/null || git checkout $DF -- client/Assets/Res/Audio/HeroClubQte/104404
git checkout $DF -- client/Assets/Res/Audio/HeroClubQte/104703/RoleF1047_104703_interact_intimate_qte.json client/Assets/Res/Audio/HeroClubQte/104703/voice
for f in $(git ls-tree --name-only $DF client/Assets/Res/Video/HeroClubVideo/ | grep -E "RoleF1044_104404_interact_intimate_qte|RoleF1047_104703_interact_intimate_qte_"); do git checkout $DF -- "$f"; done
python - "$DF" <<'PY'
import subprocess,sys,io
df=sys.argv[1]; p="gdconfig/tsv/i18n/Text__Text.tsv"
src=subprocess.run(["git","show",f"{df}:{p}"],capture_output=True).stdout.decode("utf-8").split("\n")
want={l.split("\t",1)[0]:l for l in src if "TXT_HeroClubQte_104404_" in l.split("\t",1)[0]}
dst=io.open(p,encoding="utf-8",newline="").read().split("\n")
keys=[l.split("\t",1)[0] for l in dst]
for k,l in want.items():
    assert not any(("|" in x and "TXT_HeroClubQte_104404_" in x) for x in keys), ("目标支有打包行含该 key，需手拆",k)
    if k in keys: dst[keys.index(k)]=l
    else:
        ins=len(dst)-1 if dst[-1]=="" else len(dst); dst.insert(ins,l); keys.insert(ins,k)
io.open(p,"w",encoding="utf-8",newline="").write("\n".join(dst))
chk=io.open(p,encoding="utf-8",newline="").read().split("\n")
assert all(want[k] in chk for k in want); print("Text rows synced", len(want), sorted(want))
PY
git add gdconfig/tsv/i18n/Text__Text.tsv client/Assets/Res client/Assets/Scripts
git diff --cached --stat | tail -3
