import json
import random
import threading
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, HTTPSServer
from urllib.parse import parse_qs, urlparse

HOST = "10.8.0.10"
PORT = 8443
PORT_MTLS = 8444

users = {}
PASSWORD = "netsec"


class LabSSLServer(BaseHTTPRequestHandler):
    def do_GET(self):
        """
        Handles GET requests
        """
        path, _query = self._process_url()

        match path[0]:
            case "":
                self._response(code=200, message="OK")

            case "me":
                cookie = self.headers.get("Cookie", "")

                if cookie == "":
                    self._response(401, "Session cookie is missing.")
                try:
                    session_id = int(cookie.split("=")[1])
                    if session_id in users:
                        self._response(
                            200, "OK", body=json.dumps({"user": users[session_id]})
                        )
                    else:
                        self._response(401, "Session cookie is wrong")
                except Exception:
                    print("Exception")

            case "whoami":
                pass
            case _:
                self._response(code=404, message="Page Not Found")

    def do_POST(self) -> None:
        path, _ = self._process_url()

        msg_length = int(self.headers.get("Content-Length", 0))
        if self.headers.get("Content-Type", "") != "application/json":
            self._response(415, "Wrong Content-Type")
            return

        match path[0]:
            case "login":
                msg = self.rfile.read(msg_length).decode()
                body_request = json.loads(msg)
                user, password = body_request["user"], body_request["password"]

                if password != PASSWORD:
                    self._response(401, "Wrong Password")

                session_id = random.randint(1, 9999)
                users[session_id] = user
                cookies = SimpleCookie()
                cookies["session"] = f"session_id={session_id}; Secure; HttpOnly;"
                self._response(200, "OK", cookies=cookies)

    def _process_url(self) -> tuple[list[str], dict[str, list[str]]]:
        """
        Processes the url string returning the path and query
        """
        url = urlparse(self.path)
        path = url.path.split("/")[1:]
        query = parse_qs(url.query)
        return path, query

    def _response(self, code: int, message: str, body: str = "", cookies=None) -> None:
        """
        Takes the code, message and payload
        Prepares them to further sending and sends back to the client.
        """
        self.send_response(code, message)
        payload = bytes(body, encoding="utf-8")
        self.send_header("Content-Length", f"{len(payload)}")
        self.send_header("Content-type", "application/json")
        if cookies is not None:
            for k in cookies:
                self.send_header("Set-Cookie:", cookies[k].value)
        self.end_headers()  # blank line ending the headers
        try:
            self.wfile.write(payload)
        except BlockingIOError:
            print("Failed response")


def runTLS():
    serverTLS = HTTPSServer(
        server_address=(HOST, PORT),
        RequestHandlerClass=LabSSLServer,
        certfile="lab-01/cert.pem",
        keyfile="lab-01/key.pem",
    )
    print(f"Server TLS now running on: {HOST}:{PORT}")
    serverTLS.serve_forever()


def runMTLS():
    serverMTLS = HTTPSServer(
        server_address=(HOST, PORT_MTLS),
        RequestHandlerClass=LabSSLServer,
        certfile="lab-01/cert.pem",
        keyfile="lab-01/key.pem",
    )
    print(f"Server mTLS now running on: {HOST}:{PORT_MTLS}")
    serverMTLS.serve_forever()


def run_server() -> None:
    """
    Runs the HTTP API server with the Graceful shutdown implemented.
    """
    try:
        threadTLS = threading.Thread(
           target=runTLS(),
           daemon=True,
        )
        threadTLS.start()
        serverMTLS = HTTPSServer(
            server_address=(HOST, PORT_MTLS),
            RequestHandlerClass=LabSSLServer,
            certfile="lab-01/cert.pem",
            keyfile="lab-01/key.pem",
        )
        print(f"Server mTLS now running on: {HOST}:{PORT_MTLS}")
        serverMTLS.serve_forever()
    except KeyboardInterrupt:
        print("Server shutdown...")
    finally:
        serverMTLS.server_close()
        print("Server stopped!")


if __name__ == "__main__":
    run_server()
