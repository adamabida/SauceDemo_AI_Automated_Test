'Local web interface using the Python standard library.'
import json
import mimetypes
import secrets
import threading
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse, parse_qs, unquote
from .config import ROOT, REPORTS, MODEL
from .storage import Store
from .catalog import CATALOG
from .gemini import generate, build_prompt
from .runner import prepare_run, execute_run, csv_text


class Handler(BaseHTTPRequestHandler):
    def log_message(self,format,*args):
                                                                                          
        pass

    @property
    def store(self):
        return self.server.store

    def send(self,status,data,mime='application/json; charset=utf-8',filename=None):
        if isinstance(data,(dict,list)):
            data=json.dumps(data,ensure_ascii=False)
        if isinstance(data,str):
            data=data.encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(data)))
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'")
        if filename:
            self.send_header('Content-Disposition','attachment; filename="'+filename+'"')
        self.end_headers()
        self.wfile.write(data)

    def valid_host(self):
        return self.headers.get('Host') in (f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}')

    def do_GET(self):
        if not self.valid_host():
            return self.send(403,{'error':'Host not allowed.'})
        url=urlparse(self.path)
        q=parse_qs(url.query)
        if url.path=='/api/state':
            return self.send(200,{'stories':self.store.stories(),'cases':self.store.cases(),
                'runs':self.store.runs(),'contracts':CATALOG,'audit':self.store.audit(),
                'token':self.server.csrf,'model':MODEL,'key_configured':bool(self.server.api_key)})
        if url.path=='/api/prompt':
            try:
                story=next(s for s in self.store.stories() if s['id']==q.get('story',['US-01'])[0])
                return self.send(200,{'prompt':build_prompt(story,int(q.get('count',['5'])[0]))})
            except (ValueError,StopIteration):
                return self.send(400,{'error':'Invalid story or count.'})
        if url.path=='/api/export':
            cases=self.store.cases()
            if q.get('format',['json'])[0]=='csv':
                return self.send(200,csv_text(cases),'text/csv; charset=utf-8','test_cases.csv')
            return self.send(200,json.dumps(cases,ensure_ascii=False,indent=2),'application/json; charset=utf-8','test_cases.json')
        if url.path.startswith('/reports/'):
            path=(ROOT/unquote(url.path.lstrip('/'))).resolve()
            if REPORTS.resolve() not in path.parents or not path.is_file() or path.suffix not in ('.json','.csv','.html','.xml','.log','.png'):
                return self.send(404,{'error':'File not found.'})
            return self.send(200,path.read_bytes(),mimetypes.guess_type(path.name)[0] or 'text/plain')
        assets={'/':'index.html','/app.js':'app.js','/style.css':'style.css'}
        if url.path in assets:
            path=ROOT/'sauce_ai'/'web'/assets[url.path]
            return self.send(200,path.read_bytes(),mimetypes.guess_type(path.name)[0]+'; charset=utf-8')
        self.send(404,{'error':'Page not found.'})

    def do_POST(self):
        if not self.valid_host() or self.headers.get('X-CSRF-Token')!=self.server.csrf:
            return self.send(403,{'error':'Reload the page to authorize the local operation.'})
        if self.headers.get('Origin') not in (None,f'http://127.0.0.1:{self.server.server_port}',f'http://localhost:{self.server.server_port}'):
            return self.send(403,{'error':'Origin not allowed.'})
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=2_000_000:
                raise ValueError('Invalid request size.')
            data=json.loads(self.rfile.read(size))
            if not isinstance(data,dict):
                raise ValueError('Expected a JSON object.')
            path=urlparse(self.path).path
            if path=='/api/reference':
                return self.send(200,{'added':self.store.seed()})
            if path=='/api/stories':
                self.store.save_stories(data['stories'])
                return self.send(200,{'saved':True})
            if path=='/api/case':
                case=data['case']
                existing=next((c for c in self.store.cases() if c['id']==case.get('id')),None)
                if existing:
                                                                                                  
                    for key in ('origin','generation_id','model','generated_at'):
                        if key in existing:
                            case[key]=existing[key]
                self.store.save_cases([case],'case_edited')
                return self.send(200,{'saved':True})
            if path=='/api/review':
                self.store.review(data['ids'],data['reviewer'],data.get('approve',True),data.get('semantic_confirmed',False))
                return self.send(200,{'reviewed':len(data['ids'])})
            if path=='/api/config':
                self.server.api_key=str(data.get('api_key','')).strip()
                return self.send(200,{'configured':bool(self.server.api_key)})
            if path=='/api/generate':
                cases=generate(self.store,data['story_id'],int(data.get('count',5)),self.server.api_key,data.get('model',MODEL))
                return self.send(200,{'generated':len(cases)})
            if path=='/api/run':
                if not self.server.run_lock.acquire(blocking=False):
                    return self.send(409,{'error':'A test run is already in progress.'})
                try:
                    run=prepare_run(self.store,data.get('suite','all'),data.get('browser','chrome'),data.get('ids'),data.get('headed',False))
                except Exception:
                    self.server.run_lock.release()
                    raise
                def worker():
                    try:
                        execute_run(self.store,run)
                    except Exception as exc:
                        run.update(status='error',message=type(exc).__name__+': '+str(exc))
                        self.store.save_run(run)
                    finally:
                        self.server.run_lock.release()
                threading.Thread(target=worker,daemon=True).start()
                return self.send(202,{'run_id':run['id']})
            return self.send(404,{'error':'Unknown action.'})
        except (ValueError,KeyError,TypeError) as exc:
            self.send(400,{'error':str(exc)})
        except Exception:
            self.send(500,{'error':'Internal error. Check the startup terminal.'})


def serve(port=8765):
    import os
    server=ThreadingHTTPServer(('127.0.0.1',port),Handler)
    server.store=Store()
    server.csrf=secrets.token_urlsafe(32)
    server.api_key=os.getenv('GEMINI_API_KEY','').strip()
    server.run_lock=threading.Lock()
    print(f'SauceDemo platform: http://127.0.0.1:{port}',flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nInterface stopped. Completed results are retained.')
    finally:
        server.server_close()
