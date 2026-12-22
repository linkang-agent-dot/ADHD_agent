#!/usr/bin/env bash
# 以 df 最新 tip 为底重建分支（tsv 用 row_sync / Text 按 key 重放 / 代码 3-way），不 cherry-pick、不 force push。
# 用法：bash rebuild_bf_branch.sh <新分支名> <源基点> <源tip>
#   源基点 = 源分支和 df 的 merge-base；源tip = 源分支最新提交。文件清单按 git diff 源基点..源tip 自动取。
set -euo pipefail
NEW=$1; BASE=$2; HEAD_SRC=$3
WT=${WT:?先 export WT=<目标稀疏worktree>}
cd $WT
git fetch origin dev_festival -q
git reset -q --hard
git switch -q -c $NEW origin/dev_festival
git checkout -- .githooks 2>/dev/null || true
echo "新底 df tip = $(git rev-parse --short HEAD)"
TSV=$(git diff --name-only $BASE $HEAD_SRC -- gdconfig/tsv | grep -v "i18n/Text__Text.tsv" || true)
CODE=$(git diff --name-only $BASE $HEAD_SRC -- client server | grep "\.cs$" || true)
OTHER=$(git diff --name-only $BASE $HEAD_SRC | grep -v "^gdconfig/tsv/" | grep -v "\.cs$" || true)
[ -z "$OTHER" ] || { echo "有非 tsv/cs 文件，需另行处理: $OTHER"; exit 1; }
# 1) tsv（逐字节校验）
PYTHONIOENCODING=utf-8 python C:/ADHD_agent/KB/方法论/tools/x3_row_sync_branch.py --src-repo C:/x3-project --base $BASE --head $HEAD_SRC --dst-repo $WT --files $TSV | grep -E "删|不一致|合计"
# 2) Text 按 key 重放（目标侧只允许引号差异）
if git diff --quiet $BASE $HEAD_SRC -- gdconfig/tsv/i18n/Text__Text.tsv; then :; else
  python D:/x3coupon_strike/tools/text_key_replay.py C:/x3-project $BASE $HEAD_SRC $WT/gdconfig/tsv/i18n/Text__Text.tsv
fi
# 3) 代码 3-way
for f in $CODE; do
  git show HEAD:$f > /d/x3coupon_strike/out/o.cs; git show $BASE:$f > /d/x3coupon_strike/out/b.cs; git show $HEAD_SRC:$f > /d/x3coupon_strike/out/t.cs
  git merge-file -p /d/x3coupon_strike/out/o.cs /d/x3coupon_strike/out/b.cs /d/x3coupon_strike/out/t.cs > $f || { echo "CONFLICT $f"; exit 1; }
done
# 4) 对账
diff <(git diff --numstat HEAD | sort -k3) <(git diff --numstat $BASE $HEAD_SRC | sort -k3) && echo "numstat 对账一致 [OK]" || { echo "numstat 不一致"; exit 1; }
