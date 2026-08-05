from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def _send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_body(self):
        length = int(self.headers.get('Content-Length', '0'))
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        try:
            return json.loads(raw.decode('utf-8'))
        except Exception:
            return {}

    def do_GET(self):
        path = urlparse(self.path).path

        if path == '/api/stats':
            self._send_json(200, {
                'totalVisitors': 13,
                'activeNow': 2,
                'status': 'ok'
            })
            return

        if path == '/api/streamlabs/live':
            self._send_json(200, {
                'live': False,
                'events': [],
                'connected': False
            })
            return

        if path.startswith('/api/tiktok/avatar-proxy'):
            self._send_json(200, {
                'ok': True,
                'message': 'avatar proxy fallback'
            })
            return

        super().do_GET()

    def do_POST(self):
        path = urlparse(self.path).path
        body = self._read_body()

        if path == '/api/stats/heartbeat':
            self._send_json(200, {
                'ok': True,
                'received': body
            })
            return

        if path == '/api/tiktok/live/connect':
            username = body.get('username', '').strip()
            self._send_json(200, {
                'ok': True,
                'username': username,
                'connected': bool(username)
            })
            return

        self._send_json(404, {'error': 'not found'})


if __name__ == '__main__':
    port = 8000
    httpd = ThreadingHTTPServer(('0.0.0.0', port), Handler)
    print(f'Serving on http://0.0.0.0:{port}')
    httpd.serve_forever()
