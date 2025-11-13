import json
import socket
from typing import Literal

from utils import load_env_file, os

load_env_file()

HOST = os.getenv("HOST")
PORT = int(os.getenv("PORT"))


def send_request(method: Literal["GET", "POST"], path: str, body=None):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((HOST, PORT))

    body_str = ""
    if body is not None:
        body_str = json.dumps(body)

    request = f"{method} {path} HTTP/1.1\r\n"
    request += f"Host: {HOST}:{PORT}\r\n"
    request += "Connection: close\r\n"

    if body is not None:
        request += "Content-Type: application/json\r\n"
        request += f"Content-Length: {len(body_str.encode('utf-8'))}\r\n"

    request += "\r\n"

    if body is not None:
        request += body_str

    s.sendall(request.encode("utf-8"))

    response = b""
    while True:
        chunk = s.recv(4096)
        if not chunk:
            break
        response += chunk

    s.close()

    return response.decode("utf-8")


if __name__ == "__main__":
    print("---- GET /hello ----")
    print(send_request("GET", "/hello"))

    print("\n---- GET /status ----")
    print(send_request("GET", "/status"))

    print("\n---- POST /echo ----")
    print(send_request("POST", "/echo", {"name": "Enzo", "course": "EngComp"}))

    print("\n---- POST /sum ----")
    print(send_request("POST", "/sum", {"a": 10, "b": 3}))
