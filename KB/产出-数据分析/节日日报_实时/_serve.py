import os
import http.server
import socketserver
os.chdir(r'C:\ADHD_agent\KB\产出-数据分析\节日日报_实时')
with socketserver.TCPServer(('127.0.0.1', 8766), http.server.SimpleHTTPRequestHandler) as httpd:
    httpd.serve_forever()
