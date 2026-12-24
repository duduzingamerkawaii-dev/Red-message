"""
Red-message — servidor "carteiro"
=================================
O servidor NÃO tem acesso às chaves nem ao texto das mensagens: ele só recebe
pacotes já cifrados pelo cliente, vê para quem eles vão e repassa o pacote.
Por isso ele consegue rodar em qualquer lugar com TCP público (VPS, container,
túnel etc.) sem precisar guardar segredo nenhum.

Configuração por variáveis de ambiente:
    RED_HOST      interface de escuta            (padrão: 0.0.0.0)
    RED_PORT      porta TCP                      (padrão: 1300)
    RED_PASSWORD  senha de acesso opcional       (vazio = servidor aberto)

Uso:
    python server.py
"""
import hashlib
import hmac
import json
import os
import re
import secrets
import socket
import sys
import threading
import time

HOST = os.environ.get("RED_HOST", "0.0.0.0")
PORT = int(os.environ.get("RED_PORT", "1300"))
PASSWORD = os.environ.get("RED_PASSWORD", "")
MAX_LINE = 64 * 1024  # 64 KB por pacote (o suficiente para textos longos)
USERNAME_RE = re.compile(r"^[A-Za-z0-9_-]{2,24}$")

clients = {}  # {username: Client}
clients_lock = threading.Lock()


def log(text):
    print(text, flush=True)


def clear_screen():
    if sys.stdout.isatty():
        os.system("cls" if os.name == "nt" else "clear")


class Client:
    """Um usuário conectado. O lock evita que duas threads escrevam juntas no socket."""

    def __init__(self, sock, addr):
        self.sock = sock
        self.addr = addr
        self.username = None
        self.lock = threading.Lock()

    def send(self, obj):
        line = json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n"
        with self.lock:
            try:
                self.sock.sendall(line.encode("utf-8"))
                return True
            except OSError:
                return False


def iter_lines(sock):
    """TCP é um fluxo contínuo, não mensagens separadas: aqui separamos por '\n'."""
    buf = b""
    while True:
        chunk = sock.recv(4096)
        if not chunk:
            return
        buf += chunk
        if len(buf) > MAX_LINE and b"\n" not in buf:
            raise ValueError("linha grande demais")
        while b"\n" in buf:
            line, buf = buf.split(b"\n", 1)
            if len(line) > MAX_LINE:
                raise ValueError("linha grande demais")
            yield line.rstrip(b"\r")


def broadcast_presence(username, online):
    """Avisa os demais usuários que alguém entrou ou saiu."""
    with clients_lock:
        targets = [c for name, c in clients.items() if name != username]
    for target in targets:
        target.send({"type": "presence", "username": username, "online": online})


def handle_client(sock, addr):
    sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
    conn = Client(sock, addr)
    username = None
    try:
        # Primeiro o servidor cumprimenta; se houver senha, manda um desafio (nonce).
        nonce = secrets.token_hex(16)
        conn.send({
            "type": "hello",
            "version": 1,
            "auth_required": bool(PASSWORD),
            "nonce": nonce if PASSWORD else "",
        })

        lines = iter_lines(sock)
        raw = next(lines, None)
        if raw is None:
            return
        try:
            first = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return

        # ---- Registro ----
        if not isinstance(first, dict) or first.get("type") != "register":
            conn.send({"type": "error", "code": "bad_request", "message": "Esperado registro."})
            return

        username = first.get("username")
        if not isinstance(username, str) or not USERNAME_RE.match(username):
            conn.send({"type": "error", "code": "bad_username",
                       "message": "Nome inválido: use 2 a 24 letras, números, _ ou -."})
            return

        if PASSWORD:
            expected = hashlib.sha256((nonce + PASSWORD).encode("utf-8")).hexdigest()
            proof = first.get("proof", "")
            if not isinstance(proof, str) or not hmac.compare_digest(proof, expected):
                time.sleep(1)  # atrapalha quem tenta adivinhar a senha
                log(f"[!] Senha incorreta para {username!r} de {addr[0]}")
                conn.send({"type": "error", "code": "auth_failed",
                           "message": "Senha do servidor incorreta."})
                return

        with clients_lock:
            taken = username in clients
            if not taken:
                clients[username] = conn
                online = sorted(name for name in clients if name != username)

        if taken:
            conn.send({"type": "error", "code": "username_taken",
                       "message": f"O nome '{username}' já está em uso."})
            return

        conn.username = username
        log(f"[+] {username} conectado de {addr[0]}:{addr[1]}")
        conn.send({"type": "registered", "username": username, "online": online})
        broadcast_presence(username, True)

        # ---- Loop principal: só repassa o que está dentro de "payload" ----
        for raw in lines:
            try:
                msg = json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                conn.send({"type": "error", "code": "bad_request", "message": "JSON inválido."})
                continue
            if not isinstance(msg, dict):
                continue

            mtype = msg.get("type")
            if mtype == "send":
                target_name = msg.get("to")
                payload = msg.get("payload")
                if not isinstance(target_name, str) or not isinstance(payload, dict):
                    conn.send({"type": "error", "code": "bad_request", "message": "Pacote inválido."})
                    continue
                with clients_lock:
                    target = clients.get(target_name)
                delivered = target is not None and target.send(
                    {"type": "deliver", "from": username, "payload": payload}
                )
                if delivered:
                    log(f"[>] {username} -> {target_name} (pacote cifrado encaminhado)")
                else:
                    conn.send({"type": "error", "code": "offline", "to": target_name,
                               "message": f"Usuário {target_name} está offline."})

            elif mtype == "list":
                with clients_lock:
                    online = sorted(clients)
                conn.send({"type": "online", "users": online})

            else:
                conn.send({"type": "error", "code": "bad_request",
                           "message": "Tipo de pacote desconhecido."})
    except (OSError, ValueError):
        pass
    finally:
        if username is not None:
            with clients_lock:
                if clients.get(username) is conn:
                    del clients[username]
            log(f"[-] {username} desconectado")
            broadcast_presence(username, False)
        try:
            sock.close()
        except OSError:
            pass


def main():
    clear_screen()
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        server.bind((HOST, PORT))
    except OSError as exc:
        log(f"[!] Não foi possível abrir a porta {PORT}: {exc}")
        sys.exit(1)
    server.listen(64)

    log("=" * 60)
    log("  Red-message · servidor carteiro (não lê as mensagens)")
    log(f"  Escutando em {HOST}:{PORT}")
    log(f"  Senha de acesso: {'ativada' if PASSWORD else 'desativada (servidor aberto)'}")
    log("=" * 60)

    try:
        while True:
            client, addr = server.accept()
            threading.Thread(target=handle_client, args=(client, addr), daemon=True).start()
    except KeyboardInterrupt:
        log("\n[*] Encerrando servidor...")
    finally:
        server.close()


if __name__ == "__main__":
    main()
s
