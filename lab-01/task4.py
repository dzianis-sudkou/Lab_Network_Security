import socket
import sys

UDP_IP = "localhost"
UDP_PORT = 5005


def run_server(host: str, port: int):
    # Since it's UDP we don't need a live connection like in TCP
    # instead we just receive Datagrams
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)  # Internet, UDP
    sock.bind((host, port))
    print(f"UDP server is listening on {host}:{port}")

    try:
        while True:
            data, addr = sock.recvfrom(1024)
            # print(f"Received message: {data} from {addr}")

            response = "Hello World!"
            sock.sendto(response.encode(), addr)

    except KeyboardInterrupt:
        print("Graceful shutdown")
    finally:
        sock.close()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Pass the argument: <host>")
        sys.exit(1)
    else:
        host = sys.argv[1]
        run_server(host, 4433)
