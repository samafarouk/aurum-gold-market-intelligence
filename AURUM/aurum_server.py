#!/usr/bin/env python3
"""
AURUM web server for Render.
Serves the dashboard and retrieves public FRED CSV data server-side.
No third-party Python packages or FRED API key required.
"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
from urllib.request import Request, urlopen
from pathlib import Path
import csv
import io
import os

ROOT = Path(__file__).resolve().parent
# Match the dashboard filename currently committed in the GitHub AURUM folder.
DASHBOARD = ROOT / "aurum_dashboard 3.0.html"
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
        if parsed.path in ("/", "/index.html"):
            if not DASHBOARD.exists():
                return self.send_bytes(
                    404, "text/plain; charset=utf-8",
                    b"Dashboard file not found. Check the Render Root Directory and filename."
                )
            return self.send_bytes(200, "text/html; charset=utf-8", DASHBOARD.read_bytes())

        if parsed.path == "/api/fred":
            q = parse_qs(parsed.query)
            series = q.get("id", [""])[0]
            start = q.get("cosd", ["2020-01-01"])[0]
            end = q.get("coed", ["2026-12-31"])[0]
            if series not in ALLOWED:
                return self.send_bytes(400, "text/plain; charset=utf-8", b"Unsupported FRED series")

            url = (
                "https://fred.stlouisfed.org/graph/fredgraph.csv"
                f"?id={series}&cosd={start}&coed={end}"
            )
            try:
                req = Request(url, headers={"User-Agent": "AURUM-research-dashboard/1.0"})
                with urlopen(req, timeout=25) as response:
                    raw = response.read()

                decoded = raw.decode("utf-8-sig")
                reader = csv.DictReader(io.StringIO(decoded))
                if not reader.fieldnames or "observation_date" not in reader.fieldnames or series not in reader.fieldnames:
                    raise ValueError("FRED returned an unexpected CSV format")

                rows = list(reader)
                valid = sum(
                    1 for row in rows
                    if row.get(series, "").strip() not in ("", ".")
                )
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
    port = int(os.environ.get("PORT", "8000"))
    print(f"AURUM listening on 0.0.0.0:{port}")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
