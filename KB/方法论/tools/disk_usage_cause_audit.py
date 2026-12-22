"""Read-only drive/category/recent-mtime inventory. Writes only --output artifacts.

Directory junctions and symbolic links are skipped. WOF compressed regular files
are counted without reading their content. Logical sizes include hard links and
must not be equated with physical disk allocation or seven-day net growth.
"""
import argparse
import collections
import concurrent.futures
import datetime as dt
import heapq
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
REPARSE = stat.FILE_ATTRIBUTE_REPARSE_POINT
ENV = dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0")


def normalized(p):
    return os.path.normcase(os.path.abspath(p)).rstrip("\\/")


def git(args):
    p = subprocess.run(["git", *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=ENV, timeout=45)
    return p.returncode, p.stdout.strip(), p.stderr.strip()


def worktree_inventory(repo):
    rc, output, err = git(["-C", repo, "worktree", "list", "--porcelain"])
    if rc:
        return [], [err]
    rows = []
    for block in output.split("\n\n"):
        row = dict(line.split(" ", 1) if " " in line else (line, True)
                   for line in block.splitlines())
        if not row.get("worktree") or normalized(row["worktree"]) == normalized(repo):
            continue
        path = row["worktree"]
        if not os.path.isdir(path):
            row["checkout_mode"] = "missing"
        else:
            rc, value, err = git(["-C", path, "config", "--bool", "core.sparseCheckout"])
            row["checkout_mode"] = "sparse" if rc == 0 and value == "true" else (
                "non_sparse" if rc in (0, 1) else "unknown")
            row["sparse_config_error"] = err if rc not in (0, 1) else None
        rows.append(row)
    return rows, []


def category(path, worktrees):
    p = normalized(path)
    parts = p.split(os.sep)
    for root in worktrees:
        if p == root or p.startswith(root + os.sep):
            return "worktree"
    if "x3-lfs-store" in parts or "lfs" in parts:
        return "LFS存储"
    if p.startswith(normalized(r"C:\x3-project") + os.sep):
        return "共享主仓.git" if ".git" in parts else "共享主仓工作区"
    if ".git" in parts:
        return "其他Git对象与元数据"
    if "claude-data" in parts:
        return "Cowork虚拟机与配套运行时"
    if any(x in parts for x in ("xwechat_files", "wechat files", "wechat")):
        return "微信资料与程序"
    if "docker" in p or "wsl" in p or "ext4.vhdx" in p:
        return "Docker/WSL磁盘与缓存"
    if "mumu" in p and ("vms" in parts or "shared" in p or "共享" in p):
        return "MuMu模拟器与共享数据"
    if ".svn" in parts:
        return "SVN元数据与pristine"
    if any(x in parts for x in ("uv", "pip", "npm-cache", "nuget", ".nuget")):
        return "包缓存uv/pip/npm/NuGet"
    if "unity" in parts and "cache" in parts:
        return "Unity下载缓存"
    if any(x in p for x in ("pagefile.sys", "swapfile.sys", "hiberfil.sys")):
        return "分页与休眠文件"
    if any(x in p for x in (".claude", ".codex", "_claude_archive", "_codex_archive", "codexsessions")):
        return "Claude/Codex会话与归档"
    if any(x in p for x in ("kb_录屏过程稿", "录屏", "recording", "kbrec", "x3rec")):
        return "录屏过程稿与成品"
    if any(x in p for x in ("competitorrender", "gamelab_cache", "竞品节日限定知识库")):
        return "竞品源资产与渲染/网页产物"
    if any(x.startswith("export") or x == "x3export" for x in parts):
        return "导表Export"
    if any(x in p for x in ("runtime", "localserver", "本地服")):
        return "本地服与验证运行时"
    if len(parts) > 1 and parts[1] in ("windows", "program files", "program files (x86)", "programdata", "$windows.~bt"):
        return "Windows与已安装程序"
    if len(parts) > 1 and parts[1] in ("ugit", "p2", "d盘搬迁", "c盘搬迁"):
        return "其他项目源码与历史资产"
    if "adhd_agent" in parts or "adhd_agent_冷存" in parts:
        return "知识库与冷存产物"
    if "cache" in p or "temp" in parts or ".cache" in parts:
        return "其他缓存与临时文件"
    return "其他个人/应用/工程文件"


def recent_group(root, rel):
    parts = rel.parts
    if len(parts) == 1:
        return str(root / "[根目录文件]")
    first = parts[0].lower()
    depth = 2
    if first == "users":
        depth = 4
        if len(parts) > 3 and parts[2].lower() == "appdata":
            depth = 5
    elif first == "adhd_agent" and len(parts) > 2 and parts[1].lower() == "kb":
        depth = 4
    return str(root.joinpath(*parts[:min(depth, len(parts)-1)]))


def scan_drive(root, cutoff, worktrees):
    root = Path(root)
    start = time.time()
    before = shutil.disk_usage(root)._asdict()
    directories, categories, recent = {}, collections.defaultdict(lambda: [0, 0, 0]), collections.defaultdict(lambda: [0, 0, 0])
    wt_bytes = collections.Counter()
    errors, skipped, largest = [], [], []
    counts = collections.Counter()
    # Iterative postorder avoids recursion limits on large package/repository trees.
    stack = [(root, 0, False)]
    subtotal = {}
    while stack:
        folder, depth, finishing = stack.pop()
        if finishing:
            total, files, newest = subtotal.pop(str(folder))
            if depth <= 3:
                directories[str(folder)] = dict(path=str(folder), depth=depth, bytes=total, files=files, latest_mtime=newest)
            if str(folder) != str(root):
                parent = subtotal[str(folder.parent)]
                parent[0] += total; parent[1] += files; parent[2] = max(parent[2], newest)
            if depth == 1 and total >= 2**30:
                print(json.dumps({"drive":str(root),"directory":str(folder),"logical_GiB":round(total/2**30,2)},ensure_ascii=False),flush=True)
            continue
        subtotal[str(folder)] = [0, 0, 0]
        stack.append((folder, depth, True))
        children = []
        try:
            with os.scandir(folder) as entries:
                for entry in entries:
                    try:
                        s = entry.stat(follow_symlinks=False)
                        is_dir = stat.S_ISDIR(s.st_mode)
                        if entry.is_symlink() or (is_dir and s.st_file_attributes & REPARSE):
                            skipped.append(entry.path); continue
                        if is_dir:
                            children.append((Path(entry.path),depth+1,False));continue
                        if not stat.S_ISREG(s.st_mode):
                            counts["other_entries"] += 1; continue
                        counts["files"] += 1
                        if s.st_file_attributes & REPARSE: counts["regular_reparse_files_counted"] += 1
                        if s.st_file_attributes & stat.FILE_ATTRIBUTE_COMPRESSED: counts["compressed_files"] += 1
                        meta = subtotal[str(folder)];meta[0] += s.st_size;meta[1] += 1;meta[2] = max(meta[2],s.st_mtime)
                        cat = category(entry.path,worktrees)
                        categories[cat][0] += s.st_size;categories[cat][1] += 1
                        n = normalized(entry.path)
                        for wt in worktrees:
                            if n.startswith(wt+os.sep): wt_bytes[wt] += s.st_size;break
                        if cutoff <= s.st_mtime <= start:
                            categories[cat][2] += s.st_size
                            rel=Path(entry.path).relative_to(root)
                            group=recent_group(root,rel)
                            recent[group][0] += s.st_size;recent[group][1] += 1;recent[group][2] = max(recent[group][2],s.st_mtime)
                        item=(s.st_size,entry.path,s.st_mtime)
                        if len(largest)<40: heapq.heappush(largest,item)
                        elif item>largest[0]:heapq.heapreplace(largest,item)
                    except OSError as ex:
                        counts["errors"] += 1
                        if len(errors)<100:errors.append({"path":entry.path,"error":str(ex)})
        except OSError as ex:
            counts["errors"] += 1
            if len(errors)<100:errors.append({"path":str(folder),"error":str(ex)})
        stack.extend(children)
    return {"root":str(root),"started_epoch":start,"seconds":round(time.time()-start,2),"disk_before":before,
            "disk_after":shutil.disk_usage(root)._asdict(),"directories":sorted(directories.values(),key=lambda r:-r['bytes']),
            "categories":[{"category":k,"bytes":v[0],"files":v[1],"recent7d_mtime_bytes":v[2]} for k,v in sorted(categories.items(),key=lambda kv:-kv[1][0])],
            "recent_groups":[{"path":k,"bytes":v[0],"files":v[1],"newest":v[2]} for k,v in sorted(recent.items(),key=lambda kv:-kv[1][0])],
            "worktree_bytes":dict(wt_bytes),"counts":dict(counts),"errors":errors,"skipped_directory_links_and_symlinks":skipped,
            "largest_files":[{"bytes":b,"path":p,"mtime":m} for b,p,m in sorted(largest,reverse=True)]}


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--output',required=True)
    ap.add_argument('--days',type=float,default=7);ap.add_argument('--repo',default=r'C:\x3-project')
    ap.add_argument('roots',nargs='+');a=ap.parse_args()
    wt,errors=worktree_inventory(a.repo)
    roots=[Path(x) for x in a.roots]
    assert all(r.is_dir() and r.is_absolute() and not r.lstat().st_file_attributes & REPARSE for r in roots)
    out=Path(a.output);out.parent.mkdir(parents=True,exist_ok=True)
    start=dt.datetime.now().astimezone();cutoff=start.timestamp()-a.days*86400
    data={'at':start.isoformat(),'readonly':True,'days':a.days,'cutoff_epoch':cutoff,
          'size_basis':'logical bytes; hardlink aliases can duplicate and compression lowers physical allocation; mtime footprint is not net growth',
          'worktrees':wt,'worktree_errors':errors,'drives':[]}
    wt_roots=sorted((normalized(w['worktree']) for w in wt),key=len,reverse=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(3,len(roots))) as pool:
        tasks=[pool.submit(scan_drive,r,cutoff,wt_roots) for r in roots]
        for task in concurrent.futures.as_completed(tasks):
            data['drives'].append(task.result())
            out.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    print('REPORT='+str(out),flush=True)


if __name__=='__main__':main()
