set -e
S=$1; SW=$(cygpath -w $S); cd /c/x3-project
DEV=f0ee676753642dd87674edcc7e1a35026325e772; TIP=$(git rev-parse origin/dev_festival_11); echo "DEV=$DEV TIP=$TIP"
export GIT_INDEX_FILE="$SW\final.idx"; git read-tree $DEV
declare -A MV; while IFS=$'\t' read a b; do MV[$a]=$b; done < $S/moves.txt
SKIP="client/Assets/Res/Config/Proto/ConstCfg.proto client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/ConstCfg.cs $(cat $S/dkfiles.txt | tr '\n' ' ')"
: > $S/ci.txt; n=0; rm_n=0
while read f; do
  case " $SKIP " in *" $f "*) continue;; esac
  e=$(git ls-tree $TIP -- "$f")
  dst=${MV[$f]:-$f}
  if [ -n "$e" ]; then mode=$(echo "$e"|cut -d' ' -f1); sha=$(echo "$e"|cut -d' ' -f3|cut -f1); printf '%s %s\t%s\n' "$mode" "$sha" "$dst" >> $S/ci.txt; n=$((n+1));
  else git ls-files --error-unmatch "$f" >/dev/null 2>&1 && { git update-index --force-remove "$f"; rm_n=$((rm_n+1)); } || true; fi
done < $S/bfonly_nontsv.txt
declare -A ORIG; while read f; do ORIG[${f//\//__}]=$f; done < <(cat $S/bf_files.txt $S/dkfiles.txt)
for p in $S/bfport/*; do b=$(basename $p); [ "$b" = _report.txt ] && continue; f=${ORIG[$b]}; [ -n "$f" ] || { echo "NOMAP $b"; exit 1; }; sha=$(git hash-object -w "$(cygpath -w $p)"); printf '100644 %s\t%s\n' $sha "$f" >> $S/ci.txt; done
add(){ sha=$(git hash-object -w "$(cygpath -w $2)"); printf '100644 %s\t%s\n' $sha "$1" >> $S/ci.txt; }
add client/Assets/Scripts/Entity/Player/Activity/ActivityMeta.cs $S/mf/ActivityMeta.cs.final
add server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.cs $S/mf/GiftMeta.cs.final
add gdconfig/Tools/table_exporter/GenProto.py $S/mf/GenProto.py.final
add gdconfig/Tools/table_exporter/PostProcessData.py $S/mf/PostProcessData.py.final
add gdconfig/Tools/table_exporter/def/actvonline_def.py $S/mf/actvonline_def.py.res
dk=$(GIT_INDEX_FILE="$SW\code.idx" git ls-files -s -- client/Assets/Scripts/Config/DisplayKeyConfig.cs | awk '{print $2}'); printf '100644 %s\t%s\n' $dk client/Assets/Scripts/Config/DisplayKeyConfig.cs >> $S/ci.txt
git update-index --index-info < $S/ci.txt
echo "entries=$(wc -l < $S/ci.txt) nontsv_from_tip=$n removed=$rm_n"
git diff --cached --shortstat $DEV
echo $DEV > $S/final_base.txt
