import os,json,re,urllib.request,urllib.error
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from datetime import datetime
from zoneinfo import ZoneInfo
class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/health':
            return self.send_json(200,{'status':'ok'})
        if self.path == '/api/programme':
            day=datetime.now(ZoneInfo('Europe/Paris')).strftime('%d%m%Y')
            template=os.environ.get('RACING_SOURCE_URL','')
            if not template:
                return self.send_json(503,{'error':'Source hippique non configurée'})
            try:
                req=urllib.request.Request(template.replace('{date}',day),headers={'Accept':'application/json','User-Agent':'TurfstatsAI/1.0'})
                with urllib.request.urlopen(req,timeout=12) as response:
                    data=json.loads(response.read(4000000))
                return self.send_json(200,{'date':day,'data':data})
            except Exception:
                return self.send_json(502,{'error':'Source hippique indisponible'})
        if self.path not in ('/','/index.html'):
            return self.send_json(404,{'error':'Introuvable'})
        return super().do_GET()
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
