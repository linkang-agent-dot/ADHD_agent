from ml import *
for word in ['染色','弗莱彻','互动黑屏','换色']:
 for m in api('/merge_requests?scope=all&search='+up.quote(word)+'&per_page=6'):
  if '互动' in m['title'] or '弗莱彻' in m['title']:print(m['iid'],m['title'][:68],m['state'],m['target_branch'],m['merged_at'])
