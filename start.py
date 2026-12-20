from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / 'dist'
DATA = Path(os.environ.get('DUKE3D_DATA', ROOT / 'data'))

MIME = {
    '.wasm': 'application/wasm',
    '.js': 'application/javascript',
    '.data': 'application/octet-stream',
    '.grp': 'application/octet-stream',
    '.map': 'application/octet-stream',
    '.con': 'text/plain; charset=utf-8',
}


class Handler(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, **MIME}

    def translate_path(self, path):
        url = path.split('?', 1)[0]
        if url == '/data/DUKE3D.GRP':
            return str(DATA / 'DUKE3D.GRP')
        if url == '/':
            return str(DIST / 'index.html')
        if url in ('/index.html', '/engine.js', '/engine.wasm', '/source.tar.gz'):
            return str(DIST / url[1:])
        return str(DIST / '.missing')

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def log_message(self, fmt, *args):
        pass


def main():
    if not (DIST / 'index.html').is_file():
        from build import build
        build()
    port = int(os.getenv('PORT', '8087'))
    server = ThreadingHTTPServer(('127.0.0.1', port), partial(Handler, directory=str(DIST)))
    print(f'Duke Nukem 3D: http://127.0.0.1:{port}/')
    print(f'Spieldaten: {DATA}')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
