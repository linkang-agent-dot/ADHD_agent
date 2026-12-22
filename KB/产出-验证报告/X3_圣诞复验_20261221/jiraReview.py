import sys,re
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools')
import jira_new_bug_dingtalk as j
j.JQL='project = X3NEW AND updated >= "2026-12-14" ORDER BY updated DESC'
try:
 b=j.fetch()
 print('bugs',len(b))
 for k,v in b.items():
  if re.search('大富翁|圣诞|典藏|返场|特惠|赛米拉|夜蕾|船皮|圣夜|视频|DLC|闪退|转盘|俱乐部|热更|弹窗',v['summary'],re.I):print(k,v['status'],v['summary'][:85])
except Exception as e:print(type(e).__name__)
