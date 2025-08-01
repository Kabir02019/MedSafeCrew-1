#!/usr/bin/env python3

import http.server
import socketserver
import os
from pathlib import Path

# Change to the dist directory
dist_dir = Path(__file__).parent / "dist"
os.chdir(dist_dir)

PORT = 4000
Handler = http.server.SimpleHTTPRequestHandler

class MyHTTPRequestHandler(Handler):
    def end_headers(self):
        # Add CORS headers
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()

with socketserver.TCPServer(("0.0.0.0", PORT), MyHTTPRequestHandler) as httpd:
    print(f"Serving at http://0.0.0.0:{PORT}")
    print(f"Frontend accessible at all hosts on port {PORT}")
    httpd.serve_forever()