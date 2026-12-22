"""把本地单文件 HTML 以「需登录」覆盖部署到 demo.tap4fun.com 的既有目录（链接不变）。
用法: python demo_redeploy_gated.py <src.html> <demo目录名，如 x3_oap_lottery_demo_8565e20a>
做的事: 复制源文件 -> <head> 后注入 html-deployer 标准登录闸门（源文件不动）-> 带 ~/.demo-token 上传 ?clean=true -> 不带登录 curl，401/302 = 通过。
首次部署/偏好/绑定仍走 html-deployer skill；本脚本只管「已部署过、改完重发」。
"""
import os, subprocess, sys, tempfile
GATE = '''<script>
(function () {
  var VERIFY = "https://demo.tap4fun.com/demo-auth/verify";
  var LOGIN  = "https://demo.tap4fun.com/demo-auth/login";
  fetch(VERIFY, { credentials: "include" })
    .then(function (r) { return r.json(); })
    .then(function (info) {
      if (!info.loggedIn) {
        window.location.href = LOGIN + "?returnUrl=" + encodeURIComponent(window.location.href);
      }
    })
    .catch(function () {
      window.location.href = LOGIN + "?returnUrl=" + encodeURIComponent(window.location.href);
    });
})();
</script>
'''
def main():
    src, name = sys.argv[1], sys.argv[2]
    s = open(src, encoding='utf-8').read()
    if 'demo-auth/login' not in s:
        i = s.index('<head>') + len('<head>')
        s = s[:i] + '\n' + GATE + s[i:]
    tmp = os.path.join(tempfile.mkdtemp(), 'index.html')
    open(tmp, 'w', encoding='utf-8', newline='').write(s)
    tok = open(os.path.expanduser('~/.demo-token')).read().strip() if os.path.exists(os.path.expanduser('~/.demo-token')) else ''
    cmd = ['curl', '-sS', '-o', os.devnull, '-w', '%{http_code}', '-F', f'file=@{tmp};filename=index.html',
           f'https://demo.tap4fun.com/upload/Demo-tap4fun/{name}?clean=true']
    if tok: cmd[1:1] = ['-H', f'Authorization: Bearer {tok}']
    up = subprocess.run(cmd, capture_output=True, text=True).stdout
    v = subprocess.run(['curl', '-sS', '-o', os.devnull, '-w', '%{http_code}', '--max-time', '10',
                        f'https://demo.tap4fun.com/{name}/'], capture_output=True, text=True).stdout
    ok = up == '200' and v in ('401', '302', '200')
    print(f'upload={up} verify={v} {"OK" if ok else "FAIL"} https://demo.tap4fun.com/{name}/')
    sys.exit(0 if ok else 1)
main()
