"""
TVI Enterprise NOC Dashboard — Python HTTP Server
Author: TVI Network Architecture & Engineering Team
Usage: python run_dashboard.py [--port 8080] [--host 127.0.0.1] [--no-browser]
       Open http://localhost:<port> in your browser.
"""

import argparse
import http.server
import os
import threading
import webbrowser

FALLBACK_PORTS = [8080, 8081, 8888, 3000, 0]
DASHBOARD_DIR = os.path.dirname(os.path.abspath(__file__))


class DashboardHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DASHBOARD_DIR, **kwargs)

    def log_message(self, format, *args):
        print(f"[TVI-NOC] {args[0]}")


def create_server(host: str, requested_port: int | None):
    candidates = [requested_port] if requested_port is not None else FALLBACK_PORTS
    last_err = None
    for port in candidates:
        try:
            return http.server.ThreadingHTTPServer((host, port), DashboardHandler)
        except OSError as exc:
            last_err = exc
            if requested_port is not None:
                raise
            print(f"[TVI-NOC] Port {port} unavailable ({exc}); trying next port...")
    raise last_err


def main():
    parser = argparse.ArgumentParser(description="Run TVI Enterprise NOC Dashboard server")
    parser.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=None, help="Bind port (default: auto 8080 with fallback)")
    parser.add_argument("--no-browser", action="store_true", help="Do not auto-open browser")
    args = parser.parse_args()

    server = create_server(args.host, args.port)
    actual_port = server.server_address[1]
    url = f"http://localhost:{actual_port}/index.html"

    print("=" * 60)
    print("  TVI Enterprise NOC Dashboard")
    print("  TechViet Innovations — Network Operations Center")
    print("=" * 60)
    print(f"\n  Starting server on {url}")
    print(f"  Dashboard directory: {DASHBOARD_DIR}")
    print("  Press Ctrl+C to stop.\n")

    if not args.no_browser:
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[TVI-NOC] Server stopped.")
        server.server_close()


if __name__ == "__main__":
    main()
