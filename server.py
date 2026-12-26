# -*- coding: utf-8 -*-
import json
import os
from http.server import HTTPServer, BaseHTTPRequestHandler
from grantpilot_core import OPPORTUNITIES, build_agent_card, evaluate_profile


class GrantPilotHandler(BaseHTTPRequestHandler):
    def _send(self, code: int, payload, ctype: str = "application/json; charset=utf-8"):
        body = payload if isinstance(payload, str) else json.dumps(payload, indent=2, ensure_ascii=False)
        raw = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path == "/":
            with open(os.path.join(os.path.dirname(__file__), "static", "index.html"), "r", encoding="utf-8") as f:
                return self._send(200, f.read(), "text/html; charset=utf-8")
        if self.path == "/.well-known/agent.json":
            return self._send(200, build_agent_card())
        if self.path == "/api/opportunities.jsonld":
            return self._send(200, {"@context": "https://schema.org", "itemListElement": OPPORTUNITIES})
        self._send(404, {"error": "not_found"})

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        req = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
        if self.path == "/api/a2a":
            params = req.get("params") or req
            result = evaluate_profile(params)
            return self._send(200, {"jsonrpc": "2.0", "id": req.get("id", 1), "result": result})
        self._send(404, {"error": "not_found"})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8090"))
    print(f"GrantPilot Open Agentic Web running on http://127.0.0.1:{port}")
    HTTPServer(("0.0.0.0", port), GrantPilotHandler).serve_forever()
