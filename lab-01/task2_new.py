import socket
import sys

database = {}


class HTTPRequest:
    def __init__(self):
        self.method = ""
        self.path = ""
        self.headers = {}

    def print_request():
        pass


def handle_client(client_socket: socket.socket, client_address):
    # httpRequest = HTTPRequest()
    print(f"Handle request from {client_address}")

    rfile = client_socket.makefile("rb")

    try:
        # Read the first line
        request_line = rfile.readline().decode().strip()
        if not request_line:
            return

        method, path, version = request_line.split(" ", 3)
        print(f"Request:\nMethod: {method}\nPath: {path}\nVersion: {version}")

        headers = {}
        while True:
            line = rfile.readline().decode().strip()
            if not line:  # End of headers
                break
            key, val = line.split(":", 1)
            headers[key.strip()] = val.strip()

        content_length = int(headers.get("Content-Length", 0))

        # Read the body content
        body = b""
        if content_length > 0:
            body = rfile.read(content_length)
            print(body)
        response_body = (
            "<html><body><h1>Hello from Python Raw Socket!</h1></body></html>"
        )
        response = f"""
HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
Content-Length: {len(response_body)}
Connection: close

{response_body}\r\n
        """

        client_socket.sendall(response.encode("utf-8"))
        # rfile = client_socket.makefile("r", encoding="utf-8", newline="\n")
        # wfile = client_socket.makefile("w", encoding="utf-8", newline="\n")
        # request = []
        # with client_socket, rfile, wfile:
        #     for line in rfile:
        #         if not line:
        #             break
        #         request_line = line.rstrip("\r\n")
        #         request.append(request_line)
        #         print(request_line)
        #         # response = process_command(request)
        #     # print(f"{request} -> {response}")
        #     httpRequest = HTTPRequest(request)
        #     response = "Hello World!"
        #     wfile.write(response + "\n")
        #     wfile.flush()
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
