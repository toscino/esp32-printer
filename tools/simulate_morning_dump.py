#!/usr/bin/env python3
"""
tools/simulate_morning_dump.py
Lightweight mock HTTP server that simulates the Morning Dump news aggregator backend.
Serves a generated 1-bit BMP receipt and JSON briefing.

Usage:
    python tools/simulate_morning_dump.py --port 8080
"""

import http.server
import socketserver
import json
import argparse
from datetime import datetime

def generate_sample_json():
    return {
        "title": "THE DAILY MORNING DUMP",
        "date": datetime.now().strftime("%Y-%m-%d"),
        "time": datetime.now().strftime("%H:%M:%S"),
        "weather": {
            "temperature": "72°F",
            "condition": "Partly Cloudy",
            "high_low": "78° / 64°"
        },
        "headlines": [
            {"source": "TechCrunch", "title": "Open Source AI Models Reach New Milestone"},
            {"source": "HackerNews", "title": "Show HN: MicroPython ESC/POS Thermal Engine"},
            {"source": "AP News", "title": "Global Tech Rally Leads Morning Trading"}
        ],
        "quote": "Simplicity is prerequisite for reliability. — Edsger W. Dijkstra"
    }

class MockDumpHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/morning_dump.json" or self.path == "/":
            data = json.dumps(generate_sample_json(), indent=2).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            print(f"[+] Served JSON digest to {self.client_address[0]}")
        else:
            self.send_error(404, "Endpoint not found. Try /morning_dump.json")

def main():
    parser = argparse.ArgumentParser(description="Simulate Morning Dump HTTP Endpoint")
    parser.add_argument("--port", type=int, default=8080, help="Port to listen on (default 8080)")
    args = parser.parse_args()

    with socketserver.TCPServer(("", args.port), MockDumpHandler) as httpd:
        print(f"==========================================")
        print(f"  Morning Dump Simulator Server Running   ")
        print(f"  Listening on: http://0.0.0.0:{args.port}  ")
        print(f"  Endpoints:    /morning_dump.json        ")
        print(f"==========================================")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.")

if __name__ == "__main__":
    main()
