"""清 xiaohongshu-mcp 容器里 go-rod 每次启动浏览器留下的临时 Chrome 配置目录。

背景(2026-11-26)：容器可写层 4~11 月攒到 23G，其中 /tmp/rod/user-data 下 160 个随机目录 22G，
每个是一次性 profile(rod 每次 launch 新建、不回收)。正在用的那个由运行中 chrome 的 --user-data-dir 指出。
规则：保留运行中 chrome 引用的目录 + 2 天内改过的目录，其余删；/tmp/.com.google.Chrome.* 临时文件 >2 天删。
注意：容器内删了只是 docker_data.vhdx 内部腾空，宿主 E 盘不回血(vhdx 非稀疏)；要回血需管理员 Optimize-VHD。
本脚本的作用是防止 vhdx 继续长大。Docker 没开/容器不存在时静默退出。
用法：python docker_rod_profile_cleanup.py [--dry-run]
"""
import subprocess
import sys
import datetime
import os

CONTAINER = "xiaohongshu-mcp"
LOG = r"C:\ADHD_agent\KB\_自动流水\磁盘清理\统一入口\docker_rod_cleanup_log.txt"

SH = r"""
set -e
cd /tmp/rod/user-data 2>/dev/null || { echo "NO_DIR"; exit 0; }
INUSE=$(ps -eo args | grep -v grep | grep -o 'user-data-dir=/tmp/rod/user-data/[^ ]*' | sed 's#.*/##' | sort -u)
CNT=0
for d in $(find . -maxdepth 1 -mindepth 1 -type d -mtime +2 | sed 's#^\./##'); do
  skip=0
  for u in $INUSE; do [ "$d" = "$u" ] && skip=1; done
  [ $skip = 1 ] && continue
  if [ "$DRY" = 1 ]; then echo "would_delete $d"; else rm -rf "./$d"; fi
  CNT=$((CNT+1))
done
[ "$DRY" = 1 ] || find /tmp -maxdepth 1 -name '.com.google.Chrome.*' -mtime +2 -delete 2>/dev/null || true
echo "COUNT=$CNT INUSE=$(echo $INUSE | tr '\n' ' ')"
du -sh /tmp/rod/user-data | sed 's/^/LEFT=/'
"""


def main():
    dry = "--dry-run" in sys.argv
    try:
        r = subprocess.run(["docker", "ps", "--filter", f"name=^{CONTAINER}$", "--format", "{{.Names}}"],
                           capture_output=True, text=True, timeout=60)
    except Exception as e:  # docker 不在 / 超时
        print("docker unavailable:", e)
        return
    if r.returncode != 0 or CONTAINER not in r.stdout:
        print("container not running, skip")
        return
    r = subprocess.run(["docker", "exec", "-e", f"DRY={1 if dry else 0}", CONTAINER, "sh", "-c", SH],
                       capture_output=True, text=True, timeout=600)
    out = (r.stdout + r.stderr).strip()
    print(out)
    line = f"{datetime.datetime.now():%Y-%m-%dT%H:%M:%S} {'dry-run' if dry else 'execute'} " + \
           " ".join(l for l in out.splitlines() if l.startswith(("COUNT=", "LEFT=", "NO_DIR")))
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


if __name__ == "__main__":
    main()
