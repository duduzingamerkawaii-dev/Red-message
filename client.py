r = "\033[0m"
v = "\033[31m"
import socket
import threading
import sqlite3
from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import os

#clear
os.system("cls" if os.name == "nt" else "clear")

#banner
asci = r"""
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
                           mensagens privadas  ·  criptografia de ponta a ponta  ·  v0.1
                                                      "@dudu"
"""
print(v + asci + r)
# --- Configurações ---
SERVER_IP = '127.0.0.1' # Altere para o IP do servidor ou endereço .onion do Tor
PORT = 1300

# --- Banco de Dados Local (Estilo WhatsApp) ---
def init_db():
    conn = sqlite3.connect('chat_history.db')
    conn.execute('CREATE TABLE IF NOT EXISTS messages (sender TEXT, msg TEXT)')
    conn.commit()
    return conn

def save_msg(sender, msg):
    conn = sqlite3.connect('chat_history.db')
    conn.execute('INSERT INTO messages VALUES (?, ?)', (sender, msg))
    conn.commit()
    conn.close()

# --- Lógica de Criptografia E2EE ---
class CryptoManager:
    def __init__(self):
        self.private_key = x25519.X25519PrivateKey.generate()
        self.public_key = self.private_key.public_key()
        self.shared_keys = {} # {username: derived_key}

    def get_public_key_bytes(self):
        return self.public_key.public_bytes_raw()

    def derive_key(self, peer_username, peer_public_key_bytes):
        peer_pub = x25519.X25519PublicKey.from_public_bytes(peer_public_key_bytes)
        shared_secret = self.private_key.exchange(peer_pub)
        # Derivação de chave via HKDF para AES-256 [6]
        derived_key = HKDF(
            algorithm=hashes.SHA256(),
            length=32,
            salt=None,
            info=b'chat-encryption',
        ).derive(shared_secret)
        self.shared_keys[peer_username] = derived_key

    def encrypt(self, peer_username, plaintext):
        key = self.shared_keys.get(peer_username)
        aesgcm = AESGCM(key)
        nonce = os.urandom(12)
        ciphertext = aesgcm.encrypt(nonce, plaintext.encode(), None)
        return nonce + ciphertext

    def decrypt(self, peer_username, ciphertext):
        key = self.shared_keys.get(peer_username)
        aesgcm = AESGCM(key)
        nonce = ciphertext[:12]
        data = ciphertext[12:]
        return aesgcm.decrypt(nonce, data, None).decode()

# --- Interface e Rede ---
def receive_messages(sock, crypto):
    while True:
        try:
            data = sock.recv(4096).decode('utf-8')
            if not data: break

            sender, content = data.split(":", 1)
            # Se o conteúdo for uma chave pública (troca inicial)
            if content.startswith("PUBKEY:"):
                pub_key_bytes = bytes.fromhex(content.split(":")[1])
                crypto.derive_key(sender, pub_key_bytes)
                print(f"\n[!] Chave segura estabelecida com {sender}")
            else:
                # Decripta a mensagem usando a chave compartilhada
                decrypted_msg = crypto.decrypt(sender, bytes.fromhex(content))
                print(f"\n{sender}: {decrypted_msg}")
                save_msg(sender, decrypted_msg)
        except Exception as e:
            print(f"Erro ao receber: {e}")
            break

def main():
    init_db()
    username = input("Seu nome de usuário: ")
    crypto = CryptoManager()

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((SERVER_IP, PORT))
    sock.send(username.encode('utf-8'))

    threading.Thread(target=receive_messages, args=(sock, crypto), daemon=True).start()

    print("Comandos: /key <user> (trocar chaves), /msg <user> <texto>, /hist (ver histórico)")

    while True:
        cmd = input("> ")
        if cmd.startswith("/key"):
            target = cmd.split(" ")[1]
            key_hex = crypto.get_public_key_bytes().hex()
            sock.send(f"{target}:PUBKEY:{key_hex}".encode('utf-8'))

        elif cmd.startswith("/msg"):
            parts = cmd.split(" ", 2)
            target, text = parts[1], parts[2]
            if target in crypto.shared_keys:
                encrypted_hex = crypto.encrypt(target, text).hex()
                sock.send(f"{target}:{encrypted_hex}".encode('utf-8'))
            else:
                print("Erro: Troque chaves com /key primeiro!")

        elif cmd == "/hist":
            conn = sqlite3.connect('chat_history.db')
            for row in conn.execute('SELECT * FROM messages'):
                print(f"{row[0]}: {row[1]}")
            conn.close()

if __name__ == "__main__":
    main()
