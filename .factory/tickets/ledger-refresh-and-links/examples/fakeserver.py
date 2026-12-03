"""Tiny fake GitHub API and web server for the examples. Prints its port, logs auth headers to $LOG."""
import json, os, sys
from http.server import BaseHTTPRequestHandler, HTTPServer

LOG = os.environ["LOG"]

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def reply(self, code, body=b"", ctype="application/json"):
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(body))); self.end_headers()
        if self.command != "HEAD": self.wfile.write(body)
    def do_GET(self):
        with open(LOG, "a") as f: f.write(f"{self.path} auth={self.headers.get('Authorization')}\n")
        p = self.path.split("?")[0]
        if p == "/repos/octo/hello": return self.reply(200, json.dumps({"stargazers_count": 1234, "archived": False, "default_branch": "main"}).encode())
        if p == "/repos/octo/hello/commits": return self.reply(200, json.dumps([{"commit": {"committer": {"date": "2026-11-30T10:00:00Z"}}}]).encode())
        if p == "/ok": return self.reply(200, b"ok", "text/plain")
        if p == "/limited": return self.reply(429, b"slow down", "text/plain")
        return self.reply(404, b"{}")
    do_HEAD = do_GET

srv = HTTPServer(("127.0.0.1", 0), H)
print(srv.server_address[1], flush=True)
srv.serve_forever()
