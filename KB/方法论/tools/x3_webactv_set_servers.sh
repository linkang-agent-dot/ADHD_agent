# 本地改网页活动开放服列表并热更：bash x3_webactv_set_servers.sh "服号1,服号2"（改 worktree C:/x3p-wt-webactv 的 ConstCfg.WebActivityServerList → 本地导表 → 只喂 ConstCfg.bytes+md5 行 → ReloadGameServer）
set -e
W=/c/x3p-wt-webactv
python - "$1" <<'PY'
import sys
p=r'C:\x3p-wt-webactv\gdconfig\tsv\ConstConfig__ConstCfg.tsv'
s=open(p,encoding='utf-8').read().split('\n')
for i,l in enumerate(s):
    c=l.split('\t')
    if c[0]=='WebActivityServerList': c[4]=sys.argv[1]; s[i]='\t'.join(c)
open(p,'w',encoding='utf-8',newline='').write('\n'.join(s)); print('set',sys.argv[1])
PY
cd $W/gdconfig/Tools/table_exporter && python ExportTable.py > "${TEMP:-/tmp}/x3_webactv_export.log" 2>&1 || true
grep -c "MD5 values generated" "${TEMP:-/tmp}/x3_webactv_export.log"
SRC=$W/gdconfig/temp_dev/ProtoGen; DST=$W/client/Assets/Res/Config/ProtoGen
cp $SRC/ConstCfg.bytes $DST/ConstCfg.bytes
python - <<'PY'
src=r'C:\x3p-wt-webactv\gdconfig\temp_dev\ProtoGen\AllTableDataMd5.txt'; dst=r'C:\x3p-wt-webactv\client\Assets\Res\Config\ProtoGen\AllTableDataMd5.txt'
line=[l for l in open(src,'rb').read().split(b'\n') if l.startswith(b'ConstCfg.bytes')][0]
d=open(dst,'rb').read().split(b'\n'); d=[line if l.startswith(b'ConstCfg.bytes') else l for l in d]
open(dst,'wb').write(b'\n'.join(d)); print('md5 line',line.strip())
PY
python "/c/ADHD_agent/KB/方法论/tools/x3_gm.py" --sid 3080 --wait 15 "!gm ReloadGameServer" >/dev/null 2>&1
grep -a "ReloadAllLoadedCfgByFilenames\|tables reloaded" $(ls -t $W/server/GameServer/bin/Debug/net8.0/logs/game-3080.2026*.log | head -1) | tail -2 | cut -c1-220
