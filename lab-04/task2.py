import socket
import sys
import zlib

# Peripheral = Lock
# Central = App
# ---------------------------------------
# 6d01
# NOTIFY 0x0022 dc44bc02
# WRITE  0x0025 86 5ddd 5586aa7b 81f3b78a
# NOTIFY 0x0027 84 5ddd 5586aa7b a8e2281d

# ---------------------------------------
# ---------------------------------------

# 7301
# NOTIFY 0x0022 ebf33064
# WRITE  0x0025 86 47dd 6231261d dbe9f0b6
# NOTIFY 0x0027 84 47dd 6231261d f2f86f21
# ---------------------------------------
# Encrypted layout:
# | op | counter | challenge |  CRC-32  |
#   1       2          4          4
# | 84 |   5ddd  | 5586aa7b  | a8e2281d |
# ---------------------------------------

global_counter = 630
KEY: bytes = b""


def xor(s1, s2) -> bytes:
    return bytes(a ^ b for a, b in zip(s1, s2))


def find_private_key(
    encrypted: bytes, op: bytes, counter: bytes, challenge: bytes, crc: bytes
):
    # Retrieve the opcode key part (1 byte)
    private_key = xor(encrypted[0:1], op)

    # Retrieve the counter key part (2 bytes)
    private_key += xor(encrypted[1:3], counter)

    # Retrieve the challenge key part (4 bytes)
    private_key += xor(encrypted[3:7], challenge)

    # Calculate the crc32 key part (4 bytes)
    plain = xor(encrypted[0:7], private_key)
    crc_plain = zlib.crc32(plain).to_bytes(4, "little")
    private_key += xor(crc, crc_plain)

    print(f"Private key is {private_key.hex()}")
    return private_key


def process_command(request: str) -> str:
    # handle the: NOTIFY 0x<challenge handle> <challenge, 8 hex digits>
    global global_counter

    if request.startswith("NOTIFY"):
        request_line = request.split(" ")
        handle, challenge = request_line[1], request_line[2]
        match handle:
            case "0x0022":
                op = bytes.fromhex("01")
                global_counter += 1
                counter = (global_counter).to_bytes(2)
                command = op + counter + bytes.fromhex(challenge)

                crc = zlib.crc32(command).to_bytes(4, "little")
                command += crc

                command = xor(command, KEY).hex()
                response = f"WRITE 0x0025 {command}"
                return response

            case "0x0027":
                print(request_line)
                return ""
        return ""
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
    finally:
        print(f"Connection was closed from {client_address}")


def run_server(host: str, port: int):
    global KEY

    # retrieve the private key
    KEY = find_private_key(
        bytes.fromhex("845ddd5586aa7ba8e2281d"),  # Response from lock
        bytes.fromhex("00"),  # "Success" value from lock
        bytes.fromhex("6d01"),  # Counter value
        bytes.fromhex("dc44bc02"),  # Challenge received
        bytes.fromhex("a8e2281d"),  # crc32 value
    )

    try:
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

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
    if len(sys.argv) != 2:
        print("Pass the argument: <host>")
        sys.exit(1)
    else:
        host = sys.argv[1]
        run_server(host, 9101)
