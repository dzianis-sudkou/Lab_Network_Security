import json
import random
import socket
import ssl
import sys
from urllib.parse import ParseResult, urlparse

database: dict[int, str] = {}


class HTTPHandler:
    def __init__(
        self, method: str, path: str, version: str, headers: dict, content: bytes = b""
    ):
        self.method = method
        self.path = path
        self.version = version
        self.headers = headers
        self.content = content
        self.response = b""
        self.cookies = []

    def router(self) -> str:
        url = urlparse(self.path)
        url_path = url.path.split("/")[1:]

        match self.method:
            case "GET":
                return self.route_GET(url, url_path)
            case "POST":
                return self.route_POST(url, url_path)
            # case "DELETE":
            #     return self.route_DELETE(url, url_path)
            case _:
                return self.build_response(405, "Unsupported Method")

    def route_GET(self, url: ParseResult[str], url_path: list[str]) -> str:
        match url_path[0]:
            case "":
                return self.build_response(200, "OK")
            case "me":
                try:
                    session_id = int(self.headers["Cookie"].split("=")[1])
                    user = database[session_id]
                    body = json.dumps({"user": user})
                    return self.build_response(200, "OK", body)
                except:
                    return self.build_response(401, "Session id cookie is not valid")
            case "whoami":
                return self.build_response(200, "OK")
            case _:
                return self.build_response(404, "Page Not Found")

    def route_POST(self, url: ParseResult[str], url_path: list[str]) -> str:
        if self.headers["Content-Type"] != "application/json":
            return self.build_response(415, "Wrong Content Type")

        match url_path[0]:
            case "login":
                try:
                    body = json.loads(self.content)
                    if body["password"] != "netsec":
                        return self.build_response(401, "Wrong Password")
                    session_id = random.randint(0, 29420)
                    database[session_id] = body["user"]
                    self.cookies.append(f"session_id={session_id}; Secure; HttpOnly")
                    return self.build_response(200, "OK")
                except:
                    return self.build_response(405, "Wrong Request")
            case _:
                return self.build_response(404, "What are you trying to do here?")

    def build_response(self, code: int, message, content: str = "") -> str:
        payload = f"{self.version} {code} {message}\n"
        payload += "Content-Type: application/json\n"
        for cookie in self.cookies:
            payload += f"Set-Cookie: {cookie}\n"
        payload += f"Content-Length: {len(content)}\n"
        payload += f"\n{content}\r\n"
        return payload

    def print_request(self):
        """
        Help function that prints the request info
        """
        request = f"{self.method} {self.path} {self.version}\n"
        for key, val in self.headers.items():
            request += f"{key}: {val}\n"
        request += self.content.decode()
        print(request)


def handle_client(client_socket: socket.socket, client_address):
    print(f"Request from {client_address}")
    rfile = client_socket.makefile("rb")

    try:
        request_line = rfile.readline().decode().strip()
        if not request_line:
            return
        method, path, version = request_line.split(" ", 3)

        headers = {}
        while True:
            line = rfile.readline().decode().strip()
            # End of headers
            if not line:
                break
            key, val = line.split(":", 1)
            headers[key.strip()] = val.strip()

        content_length = int(headers.get("Content-Length", 0))

        # Read the body content
        body = b""
        if content_length > 0:
            body = rfile.read(content_length)

        httpHandler = HTTPHandler(method, path, version, headers, body)

        # helps debugging
        httpHandler.print_request()

        response = httpHandler.router()
        print(f"\nResponse:\n{response}")
        client_socket.sendall(response.encode("utf-8"))
    finally:
        rfile.close()
        client_socket.close()
        print("Connection was safely closed.")


def run_server(host: str, port: int):
    try:
        context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
        context.load_cert_chain(certfile="lab-01/cert.pem", keyfile="lab-01/key.pem")

        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.bind((host, port))
        server_socket.listen(5)
        print(f"Server is listening on {host}:{port}")

        while True:
            client_socket, client_address = server_socket.accept()
            secure_stream = context.wrap_socket(client_socket, server_side=True)
            try:
                handle_client(secure_stream, client_address)
            finally:
                # secure_stream.shutdown(socket.SHUT_RDWR)
                secure_stream.close()
    except KeyboardInterrupt:
        print("Server stopped.\n")
        server_socket.close()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Pass the argument: <host>")
        sys.exit(1)
    else:
        host, port = sys.argv[1], 8443
        run_server(host, port)
