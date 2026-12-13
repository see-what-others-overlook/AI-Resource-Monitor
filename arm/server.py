"""Loopback-only dashboard and read-only API; no external calls or system writes."""
import argparse, collections, hmac, json, os, platform, secrets, threading, time, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from .monitor import Collector

ROOT=Path(__file__).resolve().parent
class State:
    def __init__(self, demo=False, interval=3):
        self.demo=demo; self.interval=interval; self.collector=Collector(); self.history=collections.deque(maxlen=240); self.lock=threading.Lock(); self.stop=threading.Event()
    def run(self):
        while not self.stop.is_set():
            try: s=self.collector.demo() if self.demo else self.collector.collect()
            except Exception as e: s={'demo':self.demo,'timestamp':None,'policy':{'state':'UNKNOWN','recommendation':'Sampling failed','reasons':[type(e).__name__],'enforced':False}}
            with self.lock: self.history.append(s)
            self.stop.wait(self.interval)
    def data(self):
        with self.lock:
            return {'snapshot':self.history[-1] if self.history else None,'history':[{'timestamp':s.get('timestamp'),'cpu_percent':s.get('cpu_percent'),'gpu_percent':s.get('gpu_percent'),'temperature_c':s.get('temperature_c'),'ram_used_bytes':s.get('ram_used_bytes')} for s in self.history]}

def handler(state, token):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*a): pass
        def reply(self,code,body,kind='application/json'):
            self.send_response(code); self.send_header('Content-Type',kind); self.send_header('Content-Length',str(len(body))); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('X-Frame-Options','DENY'); self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'"); self.end_headers(); self.wfile.write(body)
        def do_GET(self):
            if self.headers.get('Host')!=f'127.0.0.1:{self.server.server_port}': return self.reply(403,b'{"error":"host"}')
            if self.path=='/': return self.reply(200,(ROOT/'dashboard.html').read_text().replace('__TOKEN__',token).encode(),'text/html; charset=utf-8')
            if self.path in ('/api/v1/status','/api/v1/history'):
                if not hmac.compare_digest(self.headers.get('Authorization','').encode(),('Bearer '+token).encode()): return self.reply(401,b'{"error":"unauthorized"}')
                data=state.data(); value=data['snapshot'] if self.path.endswith('status') else data
                return self.reply(200,json.dumps(value,allow_nan=False).encode())
            return self.reply(404,b'{"error":"not found"}')
        def do_POST(self): self.reply(405,b'{"error":"read only"}')
    return Handler

def main():
    p=argparse.ArgumentParser(); p.add_argument('--demo',action='store_true'); p.add_argument('--port',type=int,default=8765); p.add_argument('--interval',type=float,default=3); p.add_argument('--open',action='store_true'); a=p.parse_args()
    if not 0<=a.port<=65535 or not 1<=a.interval<=60: p.error('port 0–65535; interval 1–60 seconds')
    if not a.demo and platform.system()!='Darwin': p.error('macOS required for live collection; --demo for synthetic data')
    token=secrets.token_urlsafe(32); state=State(a.demo,a.interval)
    with ThreadingHTTPServer(('127.0.0.1',a.port),handler(state,token)) as server:
        url=f'http://127.0.0.1:{server.server_port}'; print(url,flush=True); print('Read-only API bearer token (session only): '+token,flush=True)
        worker=threading.Thread(target=state.run,daemon=True); worker.start()
        if a.open: webbrowser.open(url)
        try: server.serve_forever()
        except KeyboardInterrupt: pass
        finally: state.stop.set(); worker.join(timeout=6)
if __name__=='__main__': main()
