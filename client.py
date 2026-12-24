import argparse
import getpass
import hashlib
import json
import os
import re
import socket
import sqlite3
import sys
import threading
import time
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

r = "\033[0m"
v = "\033[31m"  # vermelho (avisos/erros)
g = "\033[32m"  # verde (sucesso)

DEFAULT_SERVER = "127.0.0.1:1300"
DEFAULT_PORT = 1300
MAX_LINE = 64 * 1024
USERNAME_RE = re.compile(r"^[A-Za-z0-9_-]{2,24}$")
DB_PATH = Path(__file__).with_name("chat_history.db")

BANNER = r"""
                              ⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠙⣷⣤⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
                                  ⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠻⣿⣶⡄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
                                  ⠀⠀⠀⠀⠀⠀⠀⠀⠀⣀⣀⣀⡀⠀⠀⠀⠀⠀⠀⠙⢿⣿⣷⣄⠀⠀⠀⠀⠀⠀⠀⠀
                                  ⠀⠀⠀⠀⠀⠀⠀⣠⣾⣿⣿⣿⣿⣿⣿⠟⠀⠀⠀⠀⠈⢿⣿⣿⣷⡄⠀⠀⠀⠀⠀⠀
                                  ⠀⠀⠀⠀⠀⣠⣾⣿⣿⣿⣿⣿⣿⠟⠁⠀⠀⠀⠀⠀⠀⠀⢻⣿⣿⣿⣆⠀⠀⠀⠀⠀
                                    ⠀⠀⢀⣤⣾⣿⣿⣿⣿⣿⣿⣿⣷⡄⠀⠀⠀⠀⠀⠀⠀⠀⠈⢿⣿⣿⣿⣆⠀⠀⠀⠀
                                      ⠀⠈⠻⣿⣿⣿⣿⣿⠿⣿⣿⣿⣿⣶⣀⠀⠀⠀⠀⠀⠀⠀⠸⣿⣿⣿⣿⡄⠀⠀⠀
                                      ⠀⠀⠀⠈⠻⣿⠟⠁⠀⠈⠻⣿⣿⣿⣿⣦⣄⠀⠀⠀⠀⠀⠀⢻⣿⣿⣿⡇⠀⠀⠀
                                      ⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠻⣿⣿⣿⣿⣧⣄⠀⠀⠀⠀⠀⠀⣾⣿⣿⣿⡇⠀⠀
                                      ⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠻⣿⣿⣿⣿⣷⣄⠀⣼⣿⣿⣿⣿⠃⠀⠀⠀
                                      ⠀⠀⠀⠀⠀⠀⢀⣠⣤⣴⣶⣀⠀⠀⠀⠀⠈⠻⣿⣿⣿⣿⣿⣿⣿⣿⣿⠏⠀⠀⠀⠀
                                      ⠀⠀⠀⠀⢀⣴⣿⣿⣿⣿⣿⣿⣿⣶⣤⣤⣶⣤⣼⣿⣿⣿⣿⣿⣿⣿⡋⠀⠀⠀⠀⠀
                                      ⠀⢀⣤⣾⣿⣿⣿⡿⠛⠉⠻⢿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣷⣦⡀⠀⠀⠀⠀
                                      ⢠⣿⣿⣿⣿⣿⡟⠀⠀⠀⠀⠀⠈⠙⠛⠻⠿⠿⠿⠛⠛⠉⠉⠻⣿⣿⣿⣿⣷⣆⠀⠀
                                      ⢸⣿⣿⣿⡿⠋⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀  ⠀⠈⠻⣿⣿⣿⡿⠀⠀

########::'########:'########::::: '##::::'##:'########::'######:::'######:::::'###:::::'######:::'########:
 ##.... ##: ##.....:: ##.... ##:::: ###::'###: ##.....::'##... ##:'##... ##:::'## ##:::'##... ##:: ##.....:::
 ##:::: ##: ##::::::: ##:::: ##:::: ####'####: ##::::::: ##:::..:: ##:::..:::'##:. ##:: ##:::..::: ##:::::::
 ########:: ######::: ##:::: ##:::: ## ### ##: ######:::. ######::. ######::'##:::. ##: ##::'####: ######:::
 ##.. ##::: ##...:::: ##:::: ##:::: ##. #: ##: ##...:::::..... ##::..... ##: #########: ##::: ##:: ##...::::
 ##::. ##:: ##::::::: ##:::: ##:::: ##:.:: ##: ##:::::::'##::: ##:'##::: ##: ##.... ##: ##::: ##:: ##:::::::
 ##:::. ##: ########: ########::::: ##:::: ##: ########:. ######::. ######:: ##:::: ##:. ######::: ########:
..:::::..::........::........::::::..:::::..::........:::......::::......:::..:::::..:::......::::........::
                           mensagens privadas  ·  criptografia de ponta a ponta  ·  v0.2
                                                      "@dudu"
"""

COMMANDS_HELP = """Comandos:
  /key <usuario>            Troca chaves com a pessoa (estabelece a sessão segura)
  /msg <usuario> <texto>    Envia uma mensagem cifrada
  /fp <usuario>             Mostra a fingerprint para conferir contra MITM
  /online                   Lista quem está conectado
  /hist [usuario]           Mostra o histórico local (opcionalmente só de um contato)
  /help                     Mostra esta ajuda
  /sair                     Fecha o programa"""


# --- Banco de Dados Local (estilo WhatsApp) ---
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cols = [row[1] for row in conn.execute("PRAGMA table_info(messages)")]
    if cols == ["sender", "msg"]:
        # Banco antigo (só guardava mensagens recebidas): migra sem perder nada.
        conn.execute("ALTER TABLE messages RENAME TO messages_old")
        cols = []
    if not cols:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS messages ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "peer TEXT NOT NULL, "
            "direction TEXT NOT NULL, "  # 'in' = recebida, 'out' = enviada
            "msg TEXT NOT NULL, "
            "ts TEXT NOT NULL)"
        )
        old = conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='messages_old'"
        ).fetchone()
        if old:
            conn.execute(
                "INSERT INTO messages (peer, direction, msg, ts) "
                "SELECT sender, 'in', msg, '' FROM messages_old"
            )
            conn.execute("DROP TABLE messages_old")
    conn.commit()
    conn.close()


def save_msg(peer, direction, msg):
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO messages (peer, direction, msg, ts) VALUES (?, ?, ?, ?)",
        (peer, direction, msg, time.strftime("%Y-%m-%d %H:%M:%S")),
    )
    conn.commit()
    conn.close()


def show_history(peer=None):
    conn = sqlite3.connect(DB_PATH)
    if peer:
        rows = conn.execute(
            "SELECT peer, direction, msg, ts FROM messages WHERE peer = ? ORDER BY id", (peer,)
        ).fetchall()
    else:
        rows = conn.execute("SELECT peer, direction, msg, ts FROM messages ORDER BY id").fetchall()
    conn.close()
    if not rows:
        print("(histórico vazio)")
        return
    for row_peer, direction, msg, ts in rows:
        stamp = f"[{ts}] " if ts else ""
        if direction == "out":
            print(f"{stamp}você -> {row_peer}: {msg}")
        else:
            print(f"{stamp}{row_peer}: {msg}")


# --- Lógica de Criptografia E2EE ---
class CryptoManager:
    def __init__(self, username):
        self.username = username
        self.private_key = x25519.X25519PrivateKey.generate()
        self.public_key = self.private_key.public_key()
        self.public_bytes = self.public_key.public_bytes_raw()
        self.peer_keys = {}    # {username: bytes da chave pública do par}
        self.shared_keys = {}  # {username: chave AES-256 derivada}

    def set_peer_key(self, peer_username, peer_public_key_bytes):
        """Deriva a chave compartilhada. Retorna True se a chave do par é nova/mudou."""
        if len(peer_public_key_bytes) != 32:
            raise ValueError("chave X25519 deve ter 32 bytes")
        if self.peer_keys.get(peer_username) == peer_public_key_bytes:
            return False  # já conhecida: não precisa responder de novo (evita loop)
        peer_pub = x25519.X25519PublicKey.from_public_bytes(peer_public_key_bytes)
        shared_secret = self.private_key.exchange(peer_pub)
        # HKDF-SHA256: amarra a chave derivada ao par de usuários (evita confusão de chaves)
        first, second = sorted((self.username, peer_username))
        info = f"red-message-v1|{first}|{second}".encode("utf-8")
        derived_key = HKDF(
            algorithm=hashes.SHA256(),
            length=32,
            salt=None,
            info=info,
        ).derive(shared_secret)
        self.peer_keys[peer_username] = peer_public_key_bytes
        self.shared_keys[peer_username] = derived_key
        return True

    def fingerprint(self, peer_username):
        """Impressão digital das duas chaves públicas juntas (igual nos dois lados)."""
        if peer_username not in self.peer_keys:
            return None
        first, second = sorted((self.username, peer_username))
        pubkeys = {self.username: self.public_bytes, peer_username: self.peer_keys[peer_username]}
        h = hashlib.sha256()
        h.update(b"red-message-fp-v1|")
        h.update(f"{first}|{second}|".encode("utf-8"))
        h.update(pubkeys[first])
        h.update(pubkeys[second])
        raw = h.hexdigest().upper()
        groups = [raw[i:i + 4] for i in range(0, len(raw), 4)]
        return " ".join(groups[:8]) + "\n" + " ".join(groups[8:])

    def encrypt(self, peer_username, plaintext):
        key = self.shared_keys.get(peer_username)
        if key is None:
            raise KeyError("sem chave compartilhada")
        nonce = os.urandom(12)
        # AAD amarra o pacote ao remetente e ao destinatário (o servidor não pode trocar "de/para")
        aad = f"red-message-v1|{self.username}|{peer_username}".encode("utf-8")
        ciphertext = AESGCM(key).encrypt(nonce, plaintext.encode("utf-8"), aad)
        return nonce + ciphertext

    def decrypt(self, peer_username, ciphertext):
        key = self.shared_keys.get(peer_username)
        if key is None:
            raise KeyError("sem chave compartilhada")
        aad = f"red-message-v1|{peer_username}|{self.username}".encode("utf-8")
        nonce, data = ciphertext[:12], ciphertext[12:]
        return AESGCM(key).decrypt(nonce, data, aad).decode("utf-8")


# --- Rede ---
class LineReader:
    """Separa o fluxo TCP em linhas: cada mensagem do protocolo termina com '\n'."""

    def __init__(self, sock):
        self.sock = sock
        self.buf = b""

    def readline(self):
        while b"\n" not in self.buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                if self.buf:
                    line, self.buf = self.buf, b""
                    return line
                return None
            self.buf += chunk
            if len(self.buf) > MAX_LINE and b"\n" not in self.buf:
                raise ConnectionError("Resposta grande demais do servidor.")
        line, self.buf = self.buf.split(b"\n", 1)
        return line.rstrip(b"\r")


def send_json(sock, lock, obj):
    line = json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n"
    with lock:
        sock.sendall(line.encode("utf-8"))


def parse_server_address(value):
    """Aceita 'host' ou 'host:porta' (ex.: 127.0.0.1:1300, bore.pub:45678)."""
    value = value.strip()
    if not value:
        return "127.0.0.1", DEFAULT_PORT
    if ":" in value:
        host, port_text = value.rsplit(":", 1)
        try:
            port = int(port_text)
            if not 1 <= port <= 65535:
                raise ValueError
        except ValueError:
            raise SystemExit(f"Endereço inválido: {value!r}. Use host:porta, ex.: exemplo.com:1300")
        return host.strip("[]"), port
    return value, DEFAULT_PORT


class RedClient:
    def __init__(self, sock, reader, send_lock, username, crypto):
        self.sock = sock
        self.reader = reader
        self.send_lock = send_lock
        self.username = username
        self.crypto = crypto
        self.running = threading.Event()
        self.running.set()

    # ---- envio ----
    def send(self, obj):
        try:
            send_json(self.sock, self.send_lock, obj)
            return True
        except OSError:
            self.running.clear()
            return False

    def send_payload(self, target, payload):
        return self.send({"type": "send", "to": target, "payload": payload})

    def send_pubkey(self, target):
        payload = {"kind": "pubkey", "key": self.crypto.public_bytes.hex()}
        return self.send_payload(target, payload)

    def close(self):
        self.running.clear()
        try:
            self.sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        try:
            self.sock.close()
        except OSError:
            pass

    # ---- recebimento ----
    def receive_loop(self):
        try:
            while self.running.is_set():
                line = self.reader.readline()
                if line is None:
                    break
                try:
                    msg = json.loads(line.decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError):
                    continue
                if isinstance(msg, dict):
                    self.handle_server_message(msg)
        except (OSError, ConnectionError):
            pass
        finally:
            if self.running.is_set():
                self.running.clear()
                print(f"\n{v}[!] Conexão encerrada com o servidor.{r}")

    def handle_server_message(self, msg):
        mtype = msg.get("type")

        if mtype == "deliver":
            sender = msg.get("from")
            payload = msg.get("payload")
            if not isinstance(sender, str) or not isinstance(payload, dict):
                return
            kind = payload.get("kind")
            if kind == "pubkey":
                self.on_pubkey(sender, payload.get("key"))
            elif kind == "enc":
                self.on_encrypted(sender, payload.get("data"))

        elif mtype == "presence":
            who = msg.get("username")
            if isinstance(who, str) and who != self.username:
                print(f"\n[i] {who} {'entrou' if msg.get('online') else 'saiu'}.")

        elif mtype == "online":
            others = [u for u in (msg.get("users") or []) if u != self.username]
            print(f"\n[i] Online agora: {', '.join(others) if others else '(ninguém além de você)'}")

        elif mtype == "error":
            if msg.get("code") == "offline":
                print(f"\n{v}[!] {msg.get('to')} está offline — a mensagem não foi entregue.{r}")
            else:
                print(f"\n{v}[!] Erro do servidor: {msg.get('message', msg.get('code'))}{r}")

    def on_pubkey(self, sender, key_hex):
        try:
            peer_bytes = bytes.fromhex(key_hex)
            is_new = self.crypto.set_peer_key(sender, peer_bytes)
        except (ValueError, TypeError):
            print(f"\n{v}[!] Chave pública inválida recebida de {sender}.{r}")
            return
        if not is_new:
            return

        # Responde com a nossa chave pública (só quando a chave do outro lado é nova).
        self.send_pubkey(sender)

        print(f"\n{g}[✓] Chave segura estabelecida com {sender}{r}")
        print("    Fingerprint (compare com a outra pessoa por outro canal):")
        for line in self.crypto.fingerprint(sender).splitlines():
            print(f"    {line}")
        print("    Se os códigos forem iguais nos dois lados, não há intermediário (MITM).")

    def on_encrypted(self, sender, data_hex):
        try:
            blob = bytes.fromhex(data_hex)
            plaintext = self.crypto.decrypt(sender, blob)
        except KeyError:
            print(f"\n{v}[!] {sender} enviou uma mensagem, mas vocês ainda não têm chave. "
                  f"Rode: /key {sender}{r}")
            return
        except (InvalidTag, ValueError):
            print(f"\n{v}[!] Não consegui decifrar a mensagem de {sender}. "
                  f"A chave pode estar desatualizada: rode /key {sender}{r}")
            return
        print(f"\n{sender}: {plaintext}")
        save_msg(sender, "in", plaintext)

    # ---- comandos digitados ----
    def handle_command(self, cmd):
        head, _, rest = cmd.partition(" ")
        head = head.lower()
        rest = rest.strip()

        if head in ("/help", "/ajuda"):
            print(COMMANDS_HELP)

        elif head == "/key":
            target = rest.split()[0] if rest else ""
            if not target:
                print("Uso: /key <usuario>")
            elif target == self.username:
                print("Você não pode trocar chaves consigo mesmo.")
            elif self.send_pubkey(target):
                print(f"[i] Chave pública enviada para {target}. Aguardando a chave dele(a)...")

        elif head == "/msg":
            target, _, text = rest.partition(" ")
            target, text = target.strip(), text.strip()
            if not target or not text:
                print("Uso: /msg <usuario> <mensagem>")
            elif target == self.username:
                print("Você não pode enviar mensagem para si mesmo.")
            elif target not in self.crypto.shared_keys:
                print(f"{v}[!] Você ainda não tem uma chave segura com {target}. "
                      f"Rode /key {target} primeiro.{r}")
            else:
                blob = self.crypto.encrypt(target, text)
                if self.send_payload(target, {"kind": "enc", "data": blob.hex()}):
                    save_msg(target, "out", text)
                    print(f"{g}você -> {target}: {text}{r}")

        elif head in ("/fp", "/fingerprint"):
            target = rest.split()[0] if rest else ""
            if not target:
                print("Uso: /fp <usuario>")
            else:
                fp = self.crypto.fingerprint(target)
                if fp is None:
                    print(f"Sem chave com {target}. Rode /key {target} primeiro.")
                else:
                    print(f"Fingerprint com {target} (compare por outro canal):")
                    for line in fp.splitlines():
                        print(f"  {line}")

        elif head in ("/online", "/users"):
            self.send({"type": "list"})

        elif head == "/hist":
            target = rest.split()[0] if rest else None
            show_history(target)

        elif head in ("/sair", "/quit", "/exit"):
            return False

        elif head.startswith("/"):
            print("Comando desconhecido. Use /help para ver a lista.")

        else:
            print("Texto não enviado. Use /msg <usuario> <mensagem> (ou /help).")

        return True


def main():
    parser = argparse.ArgumentParser(description="Red-message — cliente de mensagens privadas E2EE")
    parser.add_argument("--server", help="Servidor no formato host:porta (ex.: meu-servidor.com:1300)")
    parser.add_argument("--user", help="Seu nome de usuário (se omitir, será perguntado)")
    parser.add_argument("--password", help="Senha do servidor, se houver (ou use a variável RED_PASSWORD)")
    args = parser.parse_args()

    if not sys.stdout.isatty() and hasattr(sys.stdout, "reconfigure"):
        # Evita UnicodeEncodeError quando a saída é redirecionada (ex.: para um arquivo)
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    if sys.stdout.isatty():
        os.system("cls" if os.name == "nt" else "clear")
    print(v + BANNER + r)

    server = args.server or os.environ.get("RED_SERVER")
    if not server:
        default = input(f"Servidor (host:porta) [{DEFAULT_SERVER}]: ").strip()
        server = default or DEFAULT_SERVER
    host, port = parse_server_address(server)

    username = (args.user or "").strip()
    while not USERNAME_RE.match(username):
        if username:
            print(f"{v}Nome inválido: use de 2 a 24 caracteres entre letras, números, _ e -.{r}")
        username = input("Seu nome de usuário: ").strip()

    try:
        sock = socket.create_connection((host, port), timeout=10)
    except OSError as exc:
        print(f"{v}[!] Não foi possível conectar a {host}:{port} ({exc}).{r}")
        print("    Confira o endereço, a porta e se o servidor está rodando.")
        sys.exit(1)
    sock.settimeout(None)
    try:
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
    except OSError:
        pass

    reader = LineReader(sock)
    send_lock = threading.Lock()

    def read_message():
        line = reader.readline()
        if line is None:
            raise ConnectionError("o servidor fechou a conexão")
        return json.loads(line.decode("utf-8"))

    # ---- Handshake: hello -> register -> registered ----
    try:
        hello = read_message()
        if not isinstance(hello, dict) or hello.get("type") != "hello":
            raise ConnectionError("servidor inesperado (não parece ser um servidor Red-message)")
        password = args.password or os.environ.get("RED_PASSWORD") or ""
        proof = None
        if hello.get("auth_required"):
            if not password:
                if not sys.stdin.isatty():
                    raise ConnectionError("este servidor exige senha: use --password ou RED_PASSWORD")
                password = getpass.getpass("Senha do servidor: ")
            proof = hashlib.sha256((hello.get("nonce", "") + password).encode("utf-8")).hexdigest()
        register = {"type": "register", "username": username}
        if proof is not None:
            register["proof"] = proof
        send_json(sock, send_lock, register)
        reply = read_message()
    except (OSError, ConnectionError, ValueError) as exc:
        print(f"{v}[!] Falha na conexão com o servidor: {exc}{r}")
        sock.close()
        sys.exit(1)

    if not isinstance(reply, dict) or reply.get("type") != "registered":
        message = reply.get("message") if isinstance(reply, dict) else None
        print(f"{v}[!] O servidor recusou o registro: {message or 'erro desconhecido'}{r}")
        sock.close()
        sys.exit(1)

    init_db()
    crypto = CryptoManager(username)
    client = RedClient(sock, reader, send_lock, username, crypto)
    threading.Thread(target=client.receive_loop, daemon=True).start()

    online = [u for u in reply.get("online", []) if u != username]
    print(f"{g}[✓] Conectado a {host}:{port} como {username}{r}")
    print(f"[i] Online agora: {', '.join(online) if online else '(ninguém além de você)'}")
    print(COMMANDS_HELP)

    while client.running.is_set():
        try:
            cmd = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not cmd or not client.running.is_set():
            continue
        try:
            if not client.handle_command(cmd):
                break
        except OSError:
            break

    client.close()
    print("Até logo!")


if __name__ == "__main__":
    main()
