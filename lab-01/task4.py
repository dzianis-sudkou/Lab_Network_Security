import asyncio
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPSServer
from urllib.parse import urlparse

from aioquic.asyncio import QuicConnectionProtocol, serve
from aioquic.h3.connection import H3Connection
from aioquic.h3.events import DataReceived, HeadersReceived
from aioquic.quic.configuration import QuicConfiguration
from Crypto.Hash import SHA256


class TCPHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlparse(self.path)
        match url.path:
            case "/":
                print(self.headers)
                self.send_response(200, "OK")
                self.send_header("Alt-Svc", 'h3=":4433"')
                self.end_headers()
                self.flush_headers()

            case "/proto":
                print(self.headers)
                self.send_response(200, "OK")
                self.send_header("Content-Type", "text/plain")
                self.end_headers()

                self.wfile.write(bytes("HTTP/1.1", encoding="utf-8"))


class HTTP3Handler(QuicConnectionProtocol):
    """
    Everything in aioquic is event-driven
    So it handles events

    1. Receive the QUIC connection
    2. Initialize an HTTP/3 state machine for that connection
    3. Decipher the HEADERS frame
    4. Send its own headers frame (200 OK) and its own DATA frame (Hello World)
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Each connection gets its own H3 instance
        self._h3 = H3Connection(self._quic)
        # Here Server saves all the necessary data related to the stream
        # {stream_id : (method, path)}
        self._req_meta: dict[int, tuple[str, str]] = {}
        # Buffer for the body we receive
        # {stream_id : bytearray}
        self._bodies: dict[int, bytearray] = {}

    def quic_event_received(self, event):
        for h3_event in self._h3.handle_event(event):
            if isinstance(h3_event, HeadersReceived):
                stream_id = h3_event.stream_id

                headers = {k: v for k, v in h3_event.headers}
                method = headers.get(b":method", b"").decode()
                path = headers.get(b":path", b"/").decode()
                self._req_meta[stream_id] = (method, path)

                if method in ("POST", "PUT", "PATCH"):  # receive datagram
                    self._bodies[stream_id] = bytearray()
                else:  # reply immediately
                    self._respond(stream_id, method, path, body=b"")
                    self._req_meta.pop(stream_id, None)

            elif isinstance(h3_event, DataReceived):
                stream_id = h3_event.stream_id

                # Does not save any data, if server does not expect it
                if stream_id not in self._bodies:
                    return

                self._bodies[stream_id].extend(h3_event.data)

                # If all the data has been received
                if h3_event.stream_ended:
                    method, path = self._req_meta.get(stream_id, ("", "/"))
                    payload = bytes(self._bodies.pop(stream_id, bytearray()))
                    self._respond(stream_id, method, path, payload)
                    self._req_meta.pop(stream_id, None)  # Clear the info of a stream

    # Build and send HTTP/3 response on a stream
    def _respond(self, stream_id: int, method: str, path: str, body: bytes):
        status, content_type, response_body = b"200", b"text/plain", b""

        match method:
            case "GET":
                match path:
                    case "/":
                        response_body = b""
                    case "/proto":
                        response_body = b"HTTP/3"
            case "POST":
                match path:
                    case "/hash":
                        response_body = SHA256.new(data=body).hexdigest().encode()
        headers = [
            (b":status", status),
            (b"server", b"aioquic"),
            (b"content-type", content_type),
            (b"content-length", str(len(response_body)).encode()),
            (b"alt-svc", b'h3=":4433"; ma=3600'),
        ]

        self._h3.send_headers(stream_id, headers)
        self._h3.send_data(stream_id, response_body, True)
        self.transmit()


# The Main Loop
async def main(path: str, port: int) -> None:
    print(f"Starting HTTP/3 Server on udp://{path}:{port}")

    # Configuration for the QUIC server
    server_config = QuicConfiguration(
        is_client=False,
    )
    server_config.load_cert_chain(certfile="lab-01/cert.pem", keyfile="lab-01/key.pem")

    await serve(path, port, configuration=server_config, create_protocol=HTTP3Handler)
    await asyncio.Future()  # Keeps the server running forever


def run_tcp_server(host: str, port: int = 4433):
    server = HTTPSServer(
        server_address=(host, port),
        RequestHandlerClass=TCPHandler,
        certfile="lab-01/cert.pem",
        keyfile="lab-01/key.pem",
    )
    print(f"TCP server is listening on https://{host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Provide the host value")
        sys.exit(1)

    host = sys.argv[1]
    tcpthread = threading.Thread(
        target=run_tcp_server,
        args=(host, 4433),
        daemon=True,
    )
    tcpthread.start()

    try:
        asyncio.run(main(host, 4433))
    except KeyboardInterrupt:
        print("Graceful shutdown...")
    finally:
        sys.exit(0)
