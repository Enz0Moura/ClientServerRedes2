import json
import socket

from utils import load_env_file, os

load_env_file()

HOST = os.getenv("HOST")
PORT = int(os.getenv("PORT"))


def handle_request(request: str):
    lines = request.split("\r\n")
    if not lines:
        return "400 Bad Request", "Invalid request"

    first_line = lines[0]
    try:
        method, path, _ = first_line.split(" ")
    except ValueError:
        return "400 Bad Request", "Invalid request format"

    body = ""
    if "\r\n\r\n" in request:
        body = request.split("\r\n\r\n", 1)[1]

    if method == "GET":
        if path == "/":
            return "200 OK", "Servidor ativo!"
        elif path == "/hello":
            return "200 OK", json.dumps({"message": "Hello, world!"})
        elif path == "/status":
            return "200 OK", json.dumps({"status": "running", "uptime": "ok"})
        else:
            return "404 Not Found", "Rota GET não encontrada"

    elif method == "POST":
        if path == "/echo":
            try:
                data = json.loads(body)
                return "200 OK", json.dumps({"received": data})
            except json.JSONDecodeError:
                return "400 Bad Request", "JSON inválido"
        elif path == "/sum":
            try:
                data = json.loads(body)
                a = data.get("a", 0)
                b = data.get("b", 0)
                return "200 OK", json.dumps({"sum": a + b})
            except Exception as e:
                return "400 Bad Request", f"Erro: {str(e)}"
        else:
            return "404 Not Found", "Rota POST não encontrada"

    else:
        return "405 Method Not Allowed", f"Método {method} não suportado"


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.bind((HOST, PORT))
    s.listen(5)
    print(f"Servidor rodando em http://{HOST}:{PORT}")

    while True:
        conn, addr = s.accept()
        with conn:
            request = conn.recv(4096).decode('utf-8')
            print(f"\nRequisição recebida de {addr}:\n{request}")

            status, body = handle_request(request)

            response = (
                f"HTTP/1.1 {status}\r\n"
                "Content-Type: application/json\r\n"
                f"Content-Length: {len(body.encode('utf-8'))}\r\n"
                "Connection: close\r\n"
                "\r\n"
                f"{body}"
            )
            conn.sendall(response.encode('utf-8'))
