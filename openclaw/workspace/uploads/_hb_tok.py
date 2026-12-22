import requests, os, sys, io, base64
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
app_id='cli_a934245330789ccf'
sec=os.environ.get('FEISHU_APP_SECRET','')
print('secret_len', len(sec))
if sec:
    r=requests.post('https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal',json={'app_id':app_id,'app_secret':sec},timeout=10)
    print(r.text[:200])
