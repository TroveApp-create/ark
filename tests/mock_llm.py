"""A stand-in for llama-server: /health plus a streaming chat endpoint."""
import json
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def do_GET(self):
        self.send_response(200 if self.path == "/health" else 404)
        self.end_headers()

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        assert body["stream"] and "Sources:" in body["messages"][-1]["content"]
        assert [m["role"] for m in body["messages"][1:]] in (["user"], ["user", "assistant", "user"], ["user", "assistant"] * 2 + ["user"])
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        for w in ["Boil ", "water ", "for ", "1 minute ", "[1]."]:
            self.wfile.write(f"data: {json.dumps({'choices': [{'delta': {'content': w}}]})}\n\n".encode())
            self.wfile.flush()
        self.wfile.write(b"data: [DONE]\n\n")


if __name__ == "__main__":
    time.sleep(0.5)  # pretend to load a model
    ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()
