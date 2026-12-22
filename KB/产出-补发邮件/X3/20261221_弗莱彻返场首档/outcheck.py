import sys
sys.path.insert(0,'C:/Users/linkang/.agents/skills/igame-skill/scripts')
import igame_mail_send as m
try:
 r=m._call('POST','/ark/mails',{'pageIndex':1,'pageSize':100})
 if isinstance(r,dict):print(list(r.keys())[:10]);r=r.get('data',[])
 print(type(r),len(r))
 for x in r:
  txt=str(x.get('remark',''))
  if any(k in txt for k in ['弗莱彻','小红帽','金砖','Fletcher']):print(x.get('id'),x.get('status'),txt[:44])
except BaseException as e:print(type(e).__name__)
