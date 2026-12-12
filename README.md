#  Red-message

**Mensagens privadas 1 a 1 com criptografia de ponta a ponta, entregues por um servidor "carteiro" que nunca consegue ler o conteúdo.**

![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)
![Criptografia](https://img.shields.io/badge/criptografia-E2EE-red)
![Status](https://img.shields.io/badge/status-em%20desenvolvimento-yellow)

> *"O carteiro entrega a carta, mas não consegue lê-la."*

---

##  Sobre o projeto

O **Red-message** é um mensageiro privado escrito em Python, pensado para conversas
entre **duas pessoas**. Toda a comunicação passa por um servidor central que atua
apenas como **carteiro**: ele recebe pacotes já cifrados e os encaminha ao
destinatário, sem jamais ter acesso às chaves ou ao texto original.

Na prática, isso significa que **mesmo quem controla o servidor não consegue ler as
mensagens** — só consegue ver que dois usuários estão trocando pacotes.

O projeto foi construído com foco em aprender, na prática, como funciona uma
criptografia de ponta a ponta de verdade: troca de chaves, derivação de segredo e
cifra autenticada.

---

##  Funcionalidades

-  **Criptografia de ponta a ponta (E2EE)**
-  Troca de chaves com **X25519** (Diffie-Hellman de curva elíptica)
-  Derivação de chave com **HKDF-SHA256**
-  Cifra simétrica **AES-256-GCM** (confidencialidade + integridade)
-  Servidor "carteiro" que apenas roteia pacotes cifrados
-  **Histórico local em SQLite** (estilo WhatsApp)
-  Interface de terminal simples e direta
-  Suporte a vários usuários conectados ao mesmo tempo
-  Concorrência com *threads* (um usuário por thread no servidor)

---

##  Arquitetura

```mermaid
flowchart LR
    A["Cliente A<br/>(Alice)"] -- "1. chave pública (hex)" --> S["Servidor<br/>(carteiro)"]
    S -- "2. chave pública (hex)" --> B["Cliente B<br/>(Bob)"]
    A == "3. mensagem cifrada<br/>AES-256-GCM" ==> S
    S == "4. repassa o pacote cifrado" ==> B
    A -. "mesma chave secreta<br/>X25519 + HKDF" .- B
```

O servidor **nunca** recebe a chave privada nem o texto puro: ele só vê o
*envelope* cifrado e o nome de quem deve recebê-lo.

---

##  Como funciona a criptografia

| Etapa | O que acontece |
|-------|----------------|
| 1 | Cada cliente gera um par de chaves **X25519** ao iniciar. |
| 2 | O comando `/key <usuario>` envia a **chave pública** (em hexadecimal) via servidor. |
| 3 | Ao receber a chave pública do par, cada lado calcula o **mesmo segredo compartilhado** (ECDH). |
| 4 | Esse segredo é derivado em uma chave de **256 bits** com **HKDF-SHA256**. |
| 5 | Cada mensagem é cifrada com **AES-256-GCM** usando um **nonce aleatório de 12 bytes**. |
| 6 | O destinatário decifra o pacote e salva a mensagem no histórico local. |

> O AES-GCM também garante **integridade**: se alguém alterar o pacote no caminho,
> a decifragem falha automaticamente.

---

##  Estrutura do projeto

```
Red-message/
├── client.py      # Cliente: interface, criptografia e histórico local
├── server.py      # Servidor "carteiro": roteia pacotes entre usuários
├── README.md
└── LICENSE
```

---

##  Requisitos

- **Python 3.10+**
- Biblioteca [`cryptography`](https://pypi.org/project/cryptography/)

```bash
pip install cryptography
```

---

##  Instalação

```bash
# 1. Clone o repositório
git clone https://github.com/duduzingamerkawaii-dev/Red-message.git
cd Red-message

# 2. (Opcional, recomendado) Crie um ambiente virtual
python -m venv .venv

# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

# 3. Instale a dependência
pip install cryptography
```

---

##  Como usar

### 1. Inicie o servidor

Em uma máquina que os dois clientes consigam acessar:

```bash
python server.py
```

O servidor escuta em `0.0.0.0:1300`.

### 2. Configure o cliente

Abra `client.py` e ajuste o endereço do servidor:

```python
SERVER_IP = '127.0.0.1'   # ou o IP público / endereço .onion do servidor
PORT = 1300
```

### 3. Execute o cliente (nas duas máquinas)

```bash
python client.py
```

### 4. Conversem

```text
Seu nome de usuário: alice
Comandos: /key <user> (trocar chaves), /msg <user> <texto>, /hist (ver histórico)
> /key bob
[!] Chave segura estabelecida com bob

> /msg bob oi bob, essa mensagem está cifrada 🔐
> /hist
bob: oi alice, recebi tudo certo!
```

### Comandos disponíveis

| Comando | Descrição |
|---------|-----------|
| `/key <usuario>` | Troca as chaves públicas e estabelece a sessão segura |
| `/msg <usuario> <texto>` | Envia uma mensagem cifrada |
| `/hist` | Mostra o histórico local de mensagens |

---

##  Segurança e limitações

Este é um projeto **educacional** e transparente sobre o que já faz e o que ainda falta:

-  **As chaves públicas não são autenticadas.** Sem verificar *fingerprints* por um
  canal externo, um servidor malicioso poderia se passar por um dos lados (MITM).
-  As chaves são geradas **a cada execução**, então é necessário refazer o `/key`
  em toda nova sessão.
-  O histórico (`chat_history.db`) é salvo **em texto puro** no disco local.
-  O tráfego não usa TLS: o **conteúdo** é cifrado, mas **metadados**
  (quem fala com quem e quando) ficam visíveis para quem observa a rede.
-  O servidor não possui autenticação: qualquer cliente pode escolher um nome.

> Não recomendado para cenários de alto risco sem uma auditoria de segurança.

---

##  Roadmap

- [x] Troca de chaves X25519
- [x] Cifra AES-256-GCM
- [x] Histórico local em SQLite
- [x] Servidor com múltiplos clientes simultâneos
- [ ] Verificação de *fingerprint* das chaves (anti-MITM)
- [ ] Cifrar o histórico em repouso
- [ ] Suporte a Tor (`.onion`)
- [ ] Mensagens offline (fila no servidor)
- [ ] Interface gráfica
- [ ] Testes automatizados

---

## Contribuindo

Contribuições são bem-vindas!

1. Faça um *fork* do projeto
2. Crie uma branch: `git checkout -b minha-feature`
3. Faça o *commit*: `git commit -m "feat: minha feature"`
4. Envie: `git push origin minha-feature`
5. Abra um *Pull Request*

---

##  Licença

Distribuído sob a licença **MIT**. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

---

##  Autor

**duduzingamerkawaii-dev**

- GitHub: [@duduzingamerkawaii-dev](https://github.com/duduzingamerkawaii-dev)

<p align="center">Feito com Python e muito café.</p>rivaciadade
