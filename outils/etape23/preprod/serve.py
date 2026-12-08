#!/usr/bin/env python3
"""Serveur de préproduction : imite Caddy (CSP, Cache-Control /assets 1 semaine, ETag mtime-taille, 304).
La racine servie est lue à chaque requête dans le fichier ROOTFILE (bascule base -> release à chaud)."""
import os, sys, email.utils, mimetypes
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlsplit, unquote
PORT = int(sys.argv[1]); ROOTFILE = sys.argv[2]
CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; "
       "connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'; object-src 'none'")
mimetypes.add_type('text/javascript', '.mjs'); mimetypes.add_type('image/webp', '.webp'); mimetypes.add_type('font/woff2', '.woff2')
def b36(n):
    s = ''
    while True:
        n, r = divmod(n, 36); s = '0123456789abcdefghijklmnopqrstuvwxyz'[r] + s
        if not n: return s
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self, head=False):
        root = open(ROOTFILE).read().strip()
        path = unquote(urlsplit(self.path).path)
        if '..' in path: return self.send_error(400)
        f = os.path.join(root, path.lstrip('/'))
        if os.path.isdir(f):
            if not path.endswith('/'):
                self.send_response(308); self.send_header('Location', path + '/'); self.end_headers(); return
            f = os.path.join(f, 'index.html')
        if not os.path.isfile(f): return self.send_error(404)
        st = os.stat(f)
        etag = '"%s-%s"' % (b36(int(st.st_mtime_ns)), b36(st.st_size))
        lm = email.utils.formatdate(st.st_mtime, usegmt=True)
        hdr = {'Content-Security-Policy': CSP, 'ETag': etag, 'Last-Modified': lm,
               'Content-Type': mimetypes.guess_type(f)[0] or 'application/octet-stream'}
        if path.startswith('/assets/'): hdr['Cache-Control'] = 'public, max-age=604800'
        elif f.endswith('.html') and os.path.exists(os.path.join(os.path.dirname(ROOTFILE), 'htmlnocache.flag')):
            hdr['Cache-Control'] = 'no-cache'  # simule l'expiration de la fraîcheur heuristique du HTML
        if self.headers.get('If-None-Match') == etag:
            self.send_response(304); [self.send_header(k, v) for k, v in hdr.items()]; self.end_headers(); return
        data = open(f, 'rb').read()
        self.send_response(200); [self.send_header(k, v) for k, v in hdr.items()]
        self.send_header('Content-Length', str(len(data))); self.end_headers()
        if not head: self.wfile.write(data)
    def do_HEAD(self): self.do_GET(head=True)
ThreadingHTTPServer(('127.0.0.1', PORT), H).serve_forever()
