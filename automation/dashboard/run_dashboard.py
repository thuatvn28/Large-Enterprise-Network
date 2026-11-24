"""
TVI Enterprise NOC Dashboard — Python HTTP Server
Author: TVI Network Architecture & Engineering Team
Usage: python run_dashboard.py
       Open http://localhost:8080 in your browser.
"""

import http.server
import os
import webbrowser
import threading

PORT = 8080
DASHBOARD_DIR = os.path.dirname(os.path.abspath(__file__))

class DashboardHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DASHBOARD_DIR, **kwargs)
    
    def log_message(self, format, *args):
        print(f"[TVI-NOC] {args[0]}")

def main():
    print("=" * 60)
    print("  TVI Enterprise NOC Dashboard")
    print("  TechViet Innovations — Network Operations Center")
    print("=" * 60)
    print(f"\n  Starting server on http://localhost:{PORT}")
    print(f"  Dashboard directory: {DASHBOARD_DIR}")
    print(f"  Press Ctrl+C to stop.\n")

    server = http.server.HTTPServer(('0.0.0.0', PORT), DashboardHandler)
    
    # Open browser after short delay
    def open_browser():
        webbrowser.open(f'http://localhost:{PORT}/index.html')
    
    threading.Timer(1.0, open_browser).start()
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[TVI-NOC] Server stopped.")
        server.server_close()

if __name__ == "__main__":
    main()
