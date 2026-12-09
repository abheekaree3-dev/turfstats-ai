import os,json,re,urllib.request,urllib.error
from urllib.parse import urlsplit
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from datetime import datetime
from zoneinfo import ZoneInfo
class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        self.path = urlsplit(self.path).path
        if self.path == '/favicon.ico':
            self.send_response(204)
            self.end_headers()
            return
        if self.path == '/health':
            return self.send_json(200,{'status':'ok'})
        match=re.fullmatch(r'/api/participants/(\d{1,2})/(\d{1,2})',self.path)
        if self.path == '/api/programme' or match:
            day=datetime.now(ZoneInfo('Europe/Paris')).strftime('%d%m%Y')
            template=os.environ.get('RACING_SOURCE_URL','')
            if not template:
                return self.send_json(503,{'error':'Source hippique non configurée'})
            try:
                url=template.replace('{date}',day)
                if match:
                    url+=f'/R{match[1]}/C{match[2]}/participants'
                req=urllib.request.Request(url,headers={'Accept':'application/json','User-Agent':'TurfstatsAI/1.0'})
                with urllib.request.urlopen(req,timeout=12) as response:
                    data=json.loads(response.read(4000000))
                return self.send_json(200,{'date':day,'data':data})
            except Exception:
                return self.send_json(502,{'error':'Source hippique indisponible'})
        if self.path.startswith('/api/'):
            return self.send_json(404,{'error':'Introuvable'})
        body=Path(__file__).with_name('index.html').read_bytes()
        self.send_response(200)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def send_json(self,status,data):
        body=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)
if __name__=='__main__':
    ThreadingHTTPServer(('0.0.0.0',int(os.environ.get('PORT','10000'))),Handler).serve_forever()
