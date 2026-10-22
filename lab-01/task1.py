import socket
import sys
import threading

database = {}
database_lock = threading.Lock()


def process_command(request: str) -> str:
    if request == "PING":
        return "PONG"
    elif request.startswith("ECHO "):
        return request[5:]
    elif request.startswith("SET "):
        # Format: SET <key> <value>
        parts = request.split(" ", maxsplit=2)
        if len(parts) == 3 and parts[1] != "":
            key, val = parts[1], parts[2]
            with database_lock:
                database[key] = val
            return "OK"
        return "ERR"
    elif request.startswith("GET "):
        # Format: GET <key>
        parts = request.split(" ")
        if len(parts) == 2 and parts[1] != "":
            key = parts[1]
            with database_lock:
                return database.get(key, "NOT_FOUND")
        return "ERR"
    else:
        return "ERR"


def handle_client(client_socket: socket.socket, client_address):
    try:
        rfile = client_socket.makefile("r", encoding="utf-8", newline="\n")
        wfile = client_socket.makefile("w", encoding="utf-8", newline="\n")
        with client_socket, rfile, wfile:
            for line in rfile:
                if not line:
                    break
                request = line.rstrip("\r\n")
                response = process_command(request)
                print(f"{request} -> {response}")
                wfile.write(response + "\n")
                wfile.flush()
    except Exception as e:
        print(f"Error handling the client: {e}")
    finally:
        print(f"Connection was closed from {client_address}")


def run_server(host: str, port: int):
    try:
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        server_socket.bind((host, port))
        server_socket.listen(5)
        print(f"Server is listening on {host}:{port}")

        while True:
            client_socket, client_address = server_socket.accept()
            client_thread = threading.Thread(
                target=handle_client, args=(client_socket, client_address), daemon=True
            )
            client_thread.start()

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
