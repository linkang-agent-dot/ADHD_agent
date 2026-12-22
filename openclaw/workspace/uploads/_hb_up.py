import requests, os, sys, io, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
app_id='cli_a934245330789ccf'; sec=os.environ.get('FEISHU_APP_SECRET','')
tok=requests.post('https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal',json={'app_id':app_id,'app_secret':sec},timeout=10).json()['tenant_access_token']
p=r'C:\ADHD_agent\openclaw\workspace\uploads\xhs_qrcode.png'
r=requests.post('https://open.feishu.cn/open-apis/im/v1/images',headers={'Authorization':'Bearer '+tok},data={'image_type':'message'},files={'image':('qr.png',open(p,'rb').read(),'image/png')},timeout=20)
print('raw',r.text[:400])
