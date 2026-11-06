import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse

HOST = "127.0.0.1"
PORT = 9000

token = ""


class OnionHandler(BaseHTTPRequestHandler):
    def do_GET(self):

        url = urlparse(self.path)
        print(self.headers)
        match url.path:
            case "/":
                self.send_response(200, "OK")
                self.end_headers()
                self.flush_headers()

            case "/claim":
                self.send_response(200, "OK")
                self.send_header("Content-Type", "text/plain")
                self.end_headers()

                self.wfile.write(bytes(token, "utf-8"))

    def do_POST(self):
        global token

        url = urlparse(self.path)
        match url.path:
            case "/claim":
                content = self.rfile.read(int(self.headers["Content-Length"]))
                token = content.decode()
                self.send_response(200, "OK")
                self.end_headers()
                self.flush_headers()


def run_server(host: str, port: int):
    try:
        server = HTTPServer((host, port), OnionHandler)
        print(f"Server listening on {host}:{port}")
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()


if __name__ == "__main__":
    onionThread = threading.Thread(
        target=run_server, args=("127.0.0.1", 9000), daemon=True
    )
    onionThread.start()
    run_server("10.8.0.18", 8090)
