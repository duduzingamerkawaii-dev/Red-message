import socket
import threading
import os

#clear
os.system("clear")

# Configurações de conexão
HOST = '0.0.0.0'  # Escuta em todas as interfaces
PORT = 1300       # Porta definida conforme referências de sistemas TCP [7]

clients = {} # {username: socket}

def handle_client(client_socket, addr):
    username = None
    try:
        # Primeiro dado recebido é o nome do usuário
        username = client_socket.recv(1024).decode('utf-8')
        clients[username] = client_socket
        print(f"[*] {username} conectado de {addr}")

        while True:
            data = client_socket.recv(4096)
            if not data: break

            # Formato esperado: "destinatario:mensagem"
            msg = data.decode('utf-8')
            if ":" in msg:
                target, content = msg.split(":", 1)
                if target in clients:
                    clients[target].send(f"{username}:{content}".encode('utf-8'))
                else:
                    client_socket.send(f"Erro: Usuário {target} offline".encode('utf-8'))
    except:
        pass
    finally:
        if username in clients:
            del clients[username]
        client_socket.close()

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen(5)
print(f"[*] Servidor rodando em {HOST}:{PORT}...")

while True:
    client, addr = server.accept()
    threading.Thread(target=handle_client, args=(client, addr)).start()
