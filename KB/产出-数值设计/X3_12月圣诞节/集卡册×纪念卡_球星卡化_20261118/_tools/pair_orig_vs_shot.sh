#!/usr/bin/env bash
# 用法: pair_orig_vs_shot.sh <demo目录(含 index.html 与 assets/)> <输出目录>
# 按 index.html 中 orig_unity/* 与紧随其后的 shots/* 成对拼「原件|新图」并排图（高 800）。
set -e
D="$1"; O="$2"; mkdir -p "$O"; cd "$D"
mapfile -t S < <(grep -o 'src="assets/\(orig_unity\|shots\)/[^"]*"' index.html | sed 's/src="//;s/"$//')
i=0; n=0
while [ $i -lt ${#S[@]} ]; do
  a="${S[$i]}"; b="${S[$((i+1))]:-}"
  if [[ "$a" == *orig_unity* && "$b" == *shots* ]]; then
    n=$((n+1)); out=$(printf "%s/%02d_%s__%s.jpg" "$O" $n "$(basename "${a%.*}")" "$(basename "${b%.*}")")
    ffmpeg -v error -y -i "$a" -i "$b" -filter_complex "[0]scale=-2:800,pad=iw+10:ih:0:0:white[x];[1]scale=-2:800[y];[x][y]hstack" "$out"
    i=$((i+2))
  else i=$((i+1)); fi
done
echo "pairs: $n -> $O"
