"""Local viewer server:  python3 serve.py   then open http://localhost:8842/viewer/"""
import http.server,os,sys,functools
os.chdir(os.path.dirname(os.path.abspath(__file__)))
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,'.js':'text/javascript','.glb':'model/gltf-binary','.hdr':'application/octet-stream'}
    def end_headers(s): s.send_header('Cache-Control','no-cache'); super().end_headers()
    def log_message(s,*a): pass
p=int(sys.argv[1]) if len(sys.argv)>1 else 8842
print(f'http://localhost:{p}/viewer/'); http.server.ThreadingHTTPServer(('127.0.0.1',p),H).serve_forever()
