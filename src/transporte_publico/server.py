import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from .core import demo, demo_network, plan_route
from .web import PAGE


class Handler(BaseHTTPRequestHandler):
    def _json(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/health":
            self._json(200, {"ok": True, "agente": "ara1066", "porta": 10660})
        elif self.path == "/api/demo":
            self._json(200, demo())
        elif self.path in ("/", "/index.html"):
            body = PAGE.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers(); self.wfile.write(body)
        else:
            self._json(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/api/plan":
            self._json(404, {"error": "not found"}); return
        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length) or b"{}")
            network = data.get("network") or data
            if not (network.get("legs") or network.get("lines")):
                network = demo_network()
            result = plan_route(
                network,
                data.get("origin") or network.get("origin"),
                data.get("destination") or network.get("destination"),
                data.get("transfer_penalty_min", 5.0))
            self._json(200, result)
        except Exception as e:
            self._json(400, {"error": str(e)})

    def log_message(self, *a):
        pass


def serve():
    print("ARA 1066 Public Transport Guide at http://127.0.0.1:10660")
    HTTPServer(("127.0.0.1", 10660), Handler).serve_forever()
