"""P2 服务端仓 p2/gs（GitLab id 1527, 分支 bugfix）远程查码。本机无克隆时用。
用法:
  python -X utf8 p2_gs_code.py search <词> [页数=3]   # 搜码,中文注释最准(Git Bash 下 curl 传中文会坏,本脚本用 urllib)
  python -X utf8 p2_gs_code.py file <仓内路径>          # 读文件原文
  python -X utf8 p2_gs_code.py tree <目录>              # 列一层目录
  python -X utf8 p2_gs_code.py log <路径> [条数=20]      # 该路径提交史(看开发时间/作者)
需要环境变量 GITLAB_TAP4FUN_TOKEN。"""
import os, sys, json, urllib.request, urllib.parse
B = 'https://git.tap4fun.com/api/v4/projects/1527'
REF = 'bugfix'
def get(p, q=None):
    u = B + p + ('?' + urllib.parse.urlencode(q) if q else '')
    r = urllib.request.Request(u, headers={'PRIVATE-TOKEN': os.environ['GITLAB_TAP4FUN_TOKEN']})
    return urllib.request.urlopen(r, timeout=120).read()
def main(a):
    if len(a) < 2: print(__doc__); return
    cmd, arg = a[0], a[1]
    if cmd == 'search':
        seen = set()
        for pg in range(1, (int(a[2]) if len(a) > 2 else 3) + 1):
            d = json.loads(get('/search', {'scope': 'blobs', 'search': arg, 'per_page': 100, 'page': pg, 'ref': REF}))
            if not d: break
            for x in d:
                if x['path'] in seen: continue
                seen.add(x['path'])
                print(x['path'], x['startline'], x['data'].strip().replace('\n', ' | ')[:160])
    elif cmd == 'file':
        sys.stdout.buffer.write(get('/repository/files/' + urllib.parse.quote(arg, safe='') + '/raw', {'ref': REF}))
    elif cmd == 'tree':
        for x in json.loads(get('/repository/tree', {'path': arg, 'per_page': 100, 'ref': REF})):
            print(x['type'], x['path'])
    elif cmd == 'log':
        for c in json.loads(get('/repository/commits', {'path': arg, 'ref_name': REF, 'per_page': int(a[2]) if len(a) > 2 else 20})):
            print(c['committed_date'][:10], c['author_name'], c['title'][:90])
    else:
        print(__doc__)
if __name__ == '__main__':
    main(sys.argv[1:])
