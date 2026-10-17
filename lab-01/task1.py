import socket
import threading

store = {}
store_lock = threading.Lock()


def process_command(line: str):
    if line == "PING":
        return "PONG"
    elif line.startswith("ECHO "):
        return line[5:]
    elif line.startswith("SET "):
        # Format: SET <key> <value>
        parts = line.split(" ", maxsplit=2)
        if len(parts) == 3 and parts[1] != "":
            key, val = parts[1], parts[2]
            with store_lock:
                store[key] = val
            return "OK"
        return "ERR"
    elif line.startswith("GET "):
        # Format: GET <key>
        parts = line.split(" ")
        if len(parts) == 2 and parts[1] != "":
            key = parts[1]
            with store_lock:
                return store.get(key, "NOT_FOUND")
        return "ERR"
    else:
        return "ERR"


def handle_client(client_socket: socket.socket, client_address):
    try:
        # makefile() wraps the TCP byte-stream and buffers it by lines delimited by \n
        rfile = client_socket.makefile("r", encoding="utf-8", newline="\n")
        wfile = client_socket.makefile("w", encoding="utf-8", newline="\n")

        with client_socket, rfile, wfile:
            for line in rfile:
                # Disconnect if stream closed
                if not line:
                    break
                # Strip trailing line endings (\r\n or \n)
                line = line.rstrip("\r\n")
                # Process command and format response
                response = process_command(line)
                # Every response must end with \n
                wfile.write(response + "\n")
                wfile.flush()
    except Exception as e:
        print(f"Error handling {client_address}: {e}")
    finally:
        print(f"Connection closed from {client_address}")


def start_server(host="10.8.0.12", port=9001):
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    server_socket.bind((host, port))
    server_socket.listen()
    print(f"Server listening on {host}:{port}")

    while True:
        client_socket, client_address = server_socket.accept()

        # Spawn a thread per client to handle concurrency
        thread = threading.Thread(
            target=handle_client,
            args=(client_socket, client_address),
            daemon=True,
        )
        thread.start()


if __name__ == "__main__":
    start_server()
