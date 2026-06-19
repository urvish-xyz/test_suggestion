from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from urllib.request import Request, urlopen
import json


class handler(BaseHTTPRequestHandler):

    def do_GET(self):
        params = parse_qs(urlparse(self.path).query)
        symbols = [s.strip().upper() for s in
                   params.get('symbols', [''])[0].split(',') if s.strip()]

        result = {}
        for sym in symbols:
            try:
                url = f'https://query1.finance.yahoo.com/v8/finance/chart/{sym}.NS?interval=1d&range=1d'
                req = Request(url, headers={
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                })
                with urlopen(req, timeout=10) as r:
                    data = json.loads(r.read())
                meta = data.get('chart', {}).get('result', [{}])[0].get('meta', {})
                result[sym] = meta.get('regularMarketPrice')
            except Exception:
                result[sym] = None

        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(json.dumps(result).encode())
