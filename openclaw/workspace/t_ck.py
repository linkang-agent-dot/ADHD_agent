import sqlite3, shutil, os
src=r"C:\ADHD_agent\media-crawler-mcp\browser_data\xhs_user_data_dir\Default\Network\Cookies"
dst=r"C:\Users\linkang\.openclaw\workspace\ck.db"
shutil.copy(src,dst)
c=sqlite3.connect(dst)
for r in c.execute("select host_key,name,length(value),length(encrypted_value),expires_utc from cookies"):
    print(r)
