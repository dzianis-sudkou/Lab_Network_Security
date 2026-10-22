import json
import random
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

HOST = "10.8.0.4"
PORT = 8080

notes = {}


class LabHTTPServer(BaseHTTPRequestHandler):
    def do_GET(self):
        """
        Handles GET requests
        """
        path, query = self._process_url()

        match path[0]:
            case "":
                self._response(code=200, message="OK")
            case "echo":
                text = query["msg"][0]
                body = json.dumps({"msg": text})
                self._response(code=200, message="OK", body=body)
            case "notes":
                if path[1] != "":
                    try:
                        id = int(path[1])
                        text = notes[id]
                        body = json.dumps({"id": id, "text": text})
                        self._response(code=200, message="OK", body=body)
                    except Exception:
                        self._response(code=404, message="Page Not Found")

            case _:
                self._response(code=404, message="Page Not Found")

    def do_POST(self) -> None:
        path, _ = self._process_url()

        msg_length = int(self.headers.get("Content-Length", 0))
        if self.headers.get("Content-Type", "") != "application/json":
            self._response(415, "Wrong Content-Type")
            return

        match path[0]:
            case "notes":
                try:
                    msg = self.rfile.read(msg_length).decode()
                    body_request = json.loads(msg)
                    new_id = random.randint(1, 9999)

                    # check for the correct note type
                    if type(body_request["text"]) is not str:
                        self._response(400, "Incorrect note type")
                        return

                    notes[new_id] = body_request["text"]
                    body = json.dumps({"id": new_id})
                    self._response(code=201, message="OK", body=body)
                except Exception:
                    self._response(400, "Malformed JSON")

    def do_DELETE(self) -> None:
        path, _ = self._process_url()
        try:
            id = int(path[1])
            notes.pop(id)
            self._response(204, "OK")
        except Exception:
            self._response(404, "Incorrect note to delete")

    def do_PUT(self) -> None:
        self._response(405, message="Page Not Found")

    def _process_url(self) -> tuple[list[str], dict[str, list[str]]]:
        """
        Processes the url string returning the path and query
        """
        url = urlparse(self.path)
        path = url.path.split("/")[1:]
        query = parse_qs(url.query)
        return path, query

    def _response(self, code: int, message: str, body: str = "") -> None:
        """
        Takes the code, message and payload
        Prepares them to further sending and sends back to the client.
        """
        self.send_response(code, message)
        payload = bytes(body, encoding="utf-8")
        self.send_header("Content-Length", f"{len(payload)}")
        self.send_header("Content-type", "application/json")
        self.end_headers()  # blank line ending the headers
        try:
            self.wfile.write(payload)
        except BlockingIOError:
            print("Failed response")


def run_server() -> None:
    """
    Runs the HTTP API server with the Graceful shutdown implemented.
    """
    try:
        server = HTTPServer((HOST, PORT), LabHTTPServer)
        print(f"Server now running on: {HOST}:{PORT}")
        server.serve_forever()
    except KeyboardInterrupt:
        print("Server shutdown...")
    finally:
        server.server_close()
        print("Server stopped!")


if __name__ == "__main__":
    run_server()
