#!/usr/bin/env python3
"""Forwards an agent's MCP calls to Chiplab with the run's key, and refuses the denied tools.

Usage: harness/chiplab-proxy.py <port file> <log file>

The agent gets the proxy's address instead of the key: without a key it cannot reach Chiplab
around the proxy, with curl, chiplab-cli or the REST API. Reads CHIPLAB_API_KEY,
CHIPLAB_MCP_URL and CHIPLAB_DENIED_TOOLS, a comma-separated list such as `run_test_suite,run`.
Listens on a free port of localhost and writes it to the port file.
"""
import http.client
import json
import os
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

KEY = os.environ["CHIPLAB_API_KEY"]
UPSTREAM = urlsplit(os.environ.get("CHIPLAB_MCP_URL", "http://chiplab.localhost:51739/mcp"))
DENIED = {tool for tool in os.environ.get("CHIPLAB_DENIED_TOOLS", "").split(",") if tool}
# Hop-by-hop headers, and the ones the proxy sets itself.
DROPPED_HEADERS = {"host", "authorization", "connection", "keep-alive", "transfer-encoding",
                   "content-length", "proxy-authorization", "te", "upgrade"}


def log(message: str):
    with open(sys.argv[2], "a") as file:
        file.write(f"{time.strftime('%Y-%m-%dT%H:%M:%S%z')} {message}\n")


def denied_calls(body: bytes) -> list:
    """The JSON-RPC requests in `body` that call a denied tool."""
    try:
        message = json.loads(body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return []
    requests = message if isinstance(message, list) else [message]
    return [request for request in requests
            if isinstance(request, dict) and request.get("method") == "tools/call"
            and (request.get("params") or {}).get("name") in DENIED]


def lists_tools(body: bytes) -> bool:
    try:
        return json.loads(body).get("method") == "tools/list"
    except (json.JSONDecodeError, UnicodeDecodeError, AttributeError):
        return False


def without_denied_tools(reply: bytes) -> bytes:
    """`reply` to tools/list, as JSON or as server-sent events, without the denied tools.

    Every CLI then sees the same tools: Claude Code hides denied tools by itself, Codex and Gemini do not.
    """
    def filtered(text: str) -> str:
        try:
            message = json.loads(text)
        except json.JSONDecodeError:
            return text
        tools = (message.get("result") or {}).get("tools")
        if tools is None:
            return text
        message["result"]["tools"] = [tool for tool in tools if tool.get("name") not in DENIED]
        return json.dumps(message)

    text = reply.decode()
    if not text.lstrip().startswith("{"):
        return "\n".join("data: " + filtered(line[5:].strip()) if line.startswith("data:") else line
                         for line in text.split("\n")).encode()
    return filtered(text).encode()


class Proxy(BaseHTTPRequestHandler):
    # HTTP/1.0: the response ends when the connection closes, so a streamed reply needs no framing.
    protocol_version = "HTTP/1.0"

    def do_GET(self):
        self.forward()

    def do_POST(self):
        self.forward()

    def do_DELETE(self):
        self.forward()

    def forward(self):
        # The MCP endpoint, and the public docs that the tool descriptions point to relative to it.
        # Any other path would lend the key to the REST API.
        path = urlsplit(self.path).path
        public = self.command == "GET" and path.startswith(UPSTREAM.path + "/resources/")
        if path != UPSTREAM.path and not public:
            log(f"refused {self.command} {self.path}")
            self.send_error(403, "only the MCP endpoint is forwarded")
            return

        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        refused = denied_calls(body)
        if refused:
            for request in refused:
                log(f"refused tools/call {request['params']['name']}")
            reply = [{"jsonrpc": "2.0", "id": request.get("id"),
                      "error": {"code": -32601, "message": f"tool {request['params']['name']} is not available"}}
                     for request in refused]
            self.reply(200, {"Content-Type": "application/json"},
                       json.dumps(reply if len(reply) > 1 else reply[0]).encode())
            return

        headers = {name: value for name, value in self.headers.items() if name.lower() not in DROPPED_HEADERS}
        if not public:
            headers["Authorization"] = f"Bearer {KEY}"
        connection_class = http.client.HTTPSConnection if UPSTREAM.scheme == "https" else http.client.HTTPConnection
        upstream = connection_class(UPSTREAM.netloc)
        try:
            upstream.request(self.command, self.path, body if body else None, headers)
            response = upstream.getresponse()
            if lists_tools(body):
                content_type = response.getheader("Content-Type", "application/json")
                session = response.getheader("mcp-session-id")
                headers = {"Content-Type": content_type, **({"mcp-session-id": session} if session else {})}
                self.reply(response.status, headers, without_denied_tools(response.read()))
                return
            self.send_response(response.status, response.reason)
            for name, value in response.getheaders():
                if name.lower() not in DROPPED_HEADERS:
                    self.send_header(name, value)
            self.end_headers()
            # read1 returns what has arrived, so server-sent events reach the agent as they come.
            while chunk := response.read1(65536):
                self.wfile.write(chunk)
                self.wfile.flush()
        except (ConnectionError, OSError) as error:
            log(f"upstream error on {self.command} {self.path}: {error}")
        finally:
            upstream.close()

    def reply(self, status: int, headers: dict, body: bytes):
        self.send_response(status)
        for name, value in headers.items():
            self.send_header(name, value)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        pass


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    server = ThreadingHTTPServer(("127.0.0.1", 0), Proxy)
    server.daemon_threads = True
    log(f"listening on port {server.server_port}, denied tools: {', '.join(sorted(DENIED)) or 'none'}")
    with open(sys.argv[1], "w") as file:
        file.write(str(server.server_port))
    server.serve_forever()


if __name__ == "__main__":
    main()
