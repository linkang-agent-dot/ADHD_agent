from gr_art import *
g=str(P.home()/'AppData/Roaming/npm/gws.cmd')
for text in ["name contains '全垒打' or name contains '一棒登月' or name contains 'homerun' or name contains '丰收节2026'","fullText contains '一棒登月' or fullText contains '超级全垒打'"]:
 r=subprocess.run([g,'drive','files','list','--params',json.dumps(dict(q='trashed=false and ('+text+')',fields='nextPageToken,files(id,name,webViewLink,owners(displayName),mimeType)',pageSize=100,includeItemsFromAllDrives=True,supportsAllDrives=True),ensure_ascii=False)],capture_output=True,encoding='utf8',errors='replace')
 try:
  v=json.loads(r.stdout);print('drive',list(v),len(v.get('files',[])),v.get('error',{}).get('code'))
  for x in v.get('files',[])[:15]:print(x['name'][:65],x.get('owners'),x['id'])
 except:print('err',r.returncode,re.sub(r'http\S+|[a-zA-Z0-9_-]{30,}','***',r.stderr)[:90])
