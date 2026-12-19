#!/usr/bin/env python3
"""
AURUM local data connector
Run: python aurum_server.py
Then open: http://127.0.0.1:8000
Requires internet access for live retrieval of public FRED CSV series.
Uses only Python standard-library modules; no API key or third-party packages.
"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
from urllib.request import Request, urlopen
from pathlib import Path
import csv
import io

ROOT = Path(__file__).resolve().parent
DASHBOARD = ROOT / "aurum_dashboard.html"
ALLOWED = {"DTWEXBGS", "DGS10", "DFII10", "CPIAUCSL", "FEDFUNDS", "VIXCLS"}

class Handler(BaseHTTPRequestHandler):
    def send_bytes(self, status, content_type, body):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/":
            if not DASHBOARD.exists():
                return self.send_bytes(404, "text/plain; charset=utf-8",
                                       b"aurum_dashboard.html must be in the same folder as aurum_server.py")
            return self.send_bytes(200, "text/html; charset=utf-8",
                                   DASHBOARD.read_bytes())

        if parsed.path == "/api/fred":
            q = parse_qs(parsed.query)
            series = q.get("id", [""])[0]
            start = q.get("cosd", ["2020-01-01"])[0]
            end = q.get("coed", ["2026-12-31"])[0]
            if series not in ALLOWED:
                return self.send_bytes(400, "text/plain; charset=utf-8", b"Unsupported FRED series")
            url = ("https://fred.stlouisfed.org/graph/fredgraph.csv"
                   f"?id={series}&cosd={start}&coed={end}")
            try:
                req = Request(url, headers={"User-Agent": "AURUM-research-dashboard/1.0"})
                with urlopen(req, timeout=25) as response:
                    raw = response.read()
                # Validate upstream CSV before passing it to the browser.
                decoded = raw.decode("utf-8-sig")
                reader = csv.DictReader(io.StringIO(decoded))
                if not reader.fieldnames or "observation_date" not in reader.fieldnames or series not in reader.fieldnames:
                    raise ValueError("FRED returned an unexpected CSV format")
                rows = list(reader)
                valid = sum(1 for row in rows if row.get(series, "").strip() not in ("", "."))
                if valid < 5:
                    raise ValueError("FRED returned too few valid observations")
                return self.send_bytes(200, "text/csv; charset=utf-8", raw)
            except Exception as exc:
                msg = f"Unable to retrieve {series} from FRED: {exc}".encode("utf-8", "replace")
                return self.send_bytes(502, "text/plain; charset=utf-8", msg)

        return self.send_bytes(404, "text/plain; charset=utf-8", b"Not found")

    def log_message(self, fmt, *args):
        print("[AURUM]", fmt % args)

if __name__ == "__main__":
    print("AURUM is starting...")
    print("Open http://127.0.0.1:8000 in your browser.")
    print("Keep this terminal window open while using the dashboard.")
    print("Press Ctrl+C to stop.")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
