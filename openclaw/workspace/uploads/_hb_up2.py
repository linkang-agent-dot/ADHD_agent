import requests, os, sys, io, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
app_id='cli_a934245330789ccf'; sec=os.environ.get('FEISHU_APP_SECRET','')
tok=requests.post('https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal',json={'app_id':app_id,'app_secret':sec},timeout=10).json()['tenant_access_token']
h={'Authorization':'Bearer '+tok,'Content-Type':'application/json'}
p=r'C:\ADHD_agent\openclaw\workspace\uploads\xhs_qrcode.png'
key=requests.post('https://open.feishu.cn/open-apis/im/v1/images',headers={'Authorization':'Bearer '+tok},data={'image_type':'message'},files={'image':('qr.png',open(p,'rb').read(),'image/png')},timeout=20).json()['data']['image_key']
m=requests.post('https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=open_id',headers=h,json={'receive_id':'ou_e48f6c4c0395f45b74b51525f348678b','msg_type':'image','content':json.dumps({'image_key':key})},timeout=20).json()
print('send image',m.get('code'),m.get('msg'))
