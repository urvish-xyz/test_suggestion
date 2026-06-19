from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from urllib.request import Request, urlopen
import json


class handler(BaseHTTPRequestHandler):

    def do_GET(self):
        q = parse_qs(urlparse(self.path).query).get('q', [''])[0]
        matches = []

        if q and len(q) >= 2:
            try:
                url = f'https://query1.finance.yahoo.com/v1/finance/search?q={q}'
                req = Request(url, headers={
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                })
                with urlopen(req, timeout=10) as r:
                    data = json.loads(r.read())

                seen = set()
                for item in data.get('quotes', []):
                    sym = item.get('symbol', '')
                    exch = item.get('exchange', '')
                    is_nse = sym.endswith('.NS') or exch in ('NSI',)
                    is_bse = exch == 'BSE'
                    if is_nse or is_bse:
                        clean = sym.replace('.NS', '')
                        if clean in seen:
                            continue
                        seen.add(clean)

                        name = (item.get('longname') or
                                item.get('shortname') or '')
                        matches.append({
                            'symbol': clean,
                            'name': name,
                            'exchange': exch
                        })
            except Exception:
                pass

        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(json.dumps(matches[:15]).encode())
