import json
import random
import socket
import sys
from urllib.parse import ParseResult, parse_qs, urlparse

database = {}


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

    def router(self) -> str:
        url = urlparse(self.path)
        url_path = url.path.split("/")[1:]

        match self.method:
            case "GET":
                return self.route_GET(url, url_path)
            case "POST":
                return self.route_POST(url, url_path)
            case "DELETE":
                return self.route_DELETE(url, url_path)
            case _:
                return self.build_response(405, "Unsupported Method")

    def route_GET(self, url: ParseResult[str], url_path: list[str]) -> str:
        match url_path[0]:
            case "":
                return self.build_response(200, "OK")
            case "echo":
                query = parse_qs(url.query)
                body = json.dumps({"msg": query["msg"][0]})
                return self.build_response(200, "OK", body)
            case "notes":
                try:
                    id = int(url_path[1])
                    body = json.dumps({"id": id, "text": database[id]})
                    return self.build_response(200, "OK", body)
                except:
                    return self.build_response(404, "Note not found")
            case _:
                return self.build_response(404, "Page Not Found")

    def route_POST(self, url: ParseResult[str], url_path: list[str]) -> str:
        if self.headers["Content-Type"] != "application/json":
            return self.build_response(415, "Wrong Content Type")

        match url_path[0]:
            case "notes":
                try:
                    note = json.loads(self.content)
                    if type(note["text"]) == str:
                        id = random.randint(1, 1000)
                        database[id] = note["text"]  # Save new note to the database
                        body = json.dumps({"id": id})
                        return self.build_response(201, "OK", body)
                    else:
                        return self.build_response(400, "Malformed JSON")
                except:
                    return self.build_response(400, "Malformed JSON")
            case _:
                return self.build_response(404, "What are you trying to do here?")

    def route_DELETE(self, url: ParseResult[str], url_path: list[str]) -> str:
        match url_path[0]:
            case "notes":
                try:
                    id = int(url_path[1])
                    database.pop(id)
                    return self.build_response(204, "OK")
                except:
                    return self.build_response(404, "Wrong note id")
            case _:
                return self.build_response(404, "Page Not Found")

    def build_response(self, code: int, message, content: str = "") -> str:
        payload = f"{self.version} {code} {message}\n"
        payload += "Content-Type: application/json\n"
        payload += f"Content-Length: {len(content)}\n"
        payload += f"\n{content}\r\n"
        return payload


def handle_client(client_socket: socket.socket, client_address):
    print(f"Handle request from {client_address}")
    rfile = client_socket.makefile("rb")

    try:
        request_line = rfile.readline().decode().strip()
        if not request_line:
            return
        method, path, version = request_line.split(" ", 3)
        print(f"Request:\nMethod: {method}\nPath: {path}\nVersion: {version}")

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
        response = httpHandler.router()
        print(f"\nResponse:\n{response}")
        client_socket.sendall(response.encode("utf-8"))
    finally:
        rfile.close()
        client_socket.close()
        print("Connection was safely closed.")


def run_server(host: str, port: int):
    try:
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.bind((host, port))
        server_socket.listen(5)
        print(f"Server is listening on {host}:{port}")

        while True:
            client_socket, client_address = server_socket.accept()
            handle_client(client_socket, client_address)

    except KeyboardInterrupt:
        print("Server stopped.\n")
        server_socket.close()


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Pass the arguments: host and port")
        sys.exit(1)
    else:
        host, port = sys.argv[1], int(sys.argv[2])
        run_server(host, port)
