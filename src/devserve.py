import http.server,os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,'.js':'text/javascript','.glb':'model/gltf-binary'}
    def end_headers(s): s.send_header('Cache-Control','no-store'); super().end_headers()
    def log_message(s,*a): pass
    def do_POST(s):
        n=os.path.basename(s.path); d=s.rfile.read(int(s.headers['Content-Length'])); os.makedirs('build/shots',exist_ok=True); open('build/shots/'+n,'wb').write(d); s.send_response(200); s.end_headers()
http.server.ThreadingHTTPServer(('127.0.0.1',8841),H).serve_forever()
