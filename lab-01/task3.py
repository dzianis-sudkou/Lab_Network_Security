# HTTPS server
import socket
import ssl

HOST = "10.8.0.5"
PORT = 8443


def process_command(line: str) -> str:
    path = line.split(" ")
    print(path)
    if path[1] == "/":
        return "200"
    return ""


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


def official_doc():
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(certfile="lab-01/cert.pem", keyfile="lab-01/key.pem")

    bindsocket = socket.socket()
    bindsocket.bind((HOST, PORT))
    bindsocket.listen(5)
    print(f"Server is listening on {HOST}:{PORT}...")

    while True:
        newsocket, address = bindsocket.accept()
        connstream = ctx.wrap_socket(newsocket, server_side=True)
        try:
            handle_client(connstream, address)
        finally:
            connstream.shutdown(socket.SHUT_RDWR)
            connstream.close()


if __name__ == "__main__":
    official_doc()
