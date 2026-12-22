# 按顶层目录统计大小 + 近 2 天新增量（scandir 跳 ReparsePoint/junction，不重复计搬迁链接）。
# 用法: python -I disk_top_dirs.py "C:\\" "C:\Users\linkang"   每个根列前 15。☠repack 会刷新 pack mtime，"新增"可能是重写不是真增长。
import os, sys, time, stat
RP = stat.FILE_ATTRIBUTE_REPARSE_POINT
since = time.time() - 2*86400
def walk(root):
    tot = new = 0; st=[root]
    while st:
        d = st.pop()
        try: it = os.scandir(d)
        except OSError: continue
        with it:
            for e in it:
                try:
                    s = e.stat(follow_symlinks=False)
                    if s.st_file_attributes & RP: continue
                    if e.is_dir(follow_symlinks=False): st.append(e.path)
                    else:
                        tot += s.st_size
                        if s.st_mtime > since: new += s.st_size
                except OSError: pass
    return tot, new
for root in sys.argv[1:]:
    rows=[]
    for e in os.scandir(root):
        try:
            if e.stat(follow_symlinks=False).st_file_attributes & RP: continue
        except OSError: continue
        if e.is_dir(follow_symlinks=False): t,n = walk(e.path)
        else:
            s=e.stat(follow_symlinks=False); t=s.st_size; n=t if s.st_mtime>since else 0
        rows.append((t,n,e.path))
    rows.sort(reverse=True)
    for t,n,p in rows[:15]: print(f"{t/2**30:8.2f}G  new2d {n/2**30:6.2f}G  {p}")
    print('---')
