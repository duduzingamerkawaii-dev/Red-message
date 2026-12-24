# Red-message

**Mensageiro privado 1 a 1 com criptografia de ponta a ponta (E2EE). O servidor é só um "carteiro": entrega os pacotes cifrados e nunca consegue ler o conteúdo.**

![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)
![Criptografia](https://img.shields.io/badge/criptografia-E2EE-red)
![Status](https://img.shields.io/badge/status-em%20desenvolvimento-yellow)

> *"O carteiro entrega a carta, mas não consegue lê-la."*

---

## Início rápido: PC (servidor) + Termux (cliente)

É o cenário de quem está no PC e vai conversar pelo celular usando 4G/5G:

```text
Termux (4G/5G)  ──►  bore.pub:PORTA  ──►  seu PC (server.py na porta 1300)
```

### Antes de começar (no PC)

1. Tenha Python 3.10+ com a biblioteca `cryptography` instalada:
   ```powershell
   python -c "import cryptography; print('ok')"
   ```
   Se falhar: `pip install -r requirements.txt`.
2. Baixe o **bore** para Windows em https://github.com/ekzhang/bore/releases/latest
   (arquivo `...windows...zip`), descompacte e coloque o `bore.exe` na pasta do projeto.
3. Abra a pasta do projeto e abra **3 terminais** nela. No Windows 11: clique com o
   botão direito dentro da pasta → **"Abrir no Terminal"**. Ou, em cada terminal:
   ```powershell
   cd "C:\Users\duduzin-lindo\Documents\Red-message-main\Red-message-main"
   ```

### Terminal 1 — servidor (deixe aberto)

```powershell
$env:RED_PASSWORD = "troque-esta-senha"
python server.py
```

Deve aparecer:

```text
  Red-message · servidor carteiro (não lê as mensagens)
  Escutando em 0.0.0.0:1300
  Senha de acesso: ativada
```

Se o Windows perguntar sobre firewall, permita em redes privadas.

### Terminal 2 — túnel público (deixe aberto)

```powershell
.\bore.exe local 1300 --to bore.pub
```

Deve aparecer algo como:

```text
listening at bore.pub:45678
```

**Anote `bore.pub:45678`** (a porta é aleatória e muda a cada reinício do bore).

### Terminal 3 — passar o `client.py` para o celular (temporário)

No Termux dá para baixar o arquivo direto do PC pela rede local. No PC:

```powershell
python -m http.server 8000
ipconfig
```

Anote o **Endereço IPv4** do adaptador conectado ao mesmo roteador do celular
(ex.: `192.168.1.12`).

No **Termux**, com o celular no **mesmo Wi-Fi**:

```bash
pkg update && pkg upgrade -y
pkg install -y python python-cryptography curl
curl -O http://IP_DO_PC:8000/client.py
ls -l client.py
```

Troque `IP_DO_PC` pelo IPv4 que apareceu no `ipconfig` (ex.:
`curl -O http://192.168.1.12:8000/client.py`).

Quando o `client.py` aparecer na lista, aperte `Ctrl+C` no Terminal 3. Pode
desligar o Wi-Fi do celular e ficar no **4G/5G** para testar de verdade pela
internet.

> **Importante no Termux:** instale a criptografia com
> `pkg install python-cryptography`. **Não** use `pip install cryptography` no
> Termux (a versão do PyPI costuma falhar no Android).

### No Termux — conectar e conversar

```bash
termux-wake-lock
python client.py --server bore.pub:45678
```

Troque `45678` pela porta que o bore mostrou. O cliente pergunta:

```text
Seu nome de usuário: dudu
Senha do servidor: (a mesma do RED_PASSWORD)
```

### Teste no PC — segundo cliente

No Terminal 3 (o do `http.server`, já parado), rode:

```powershell
python client.py --server 127.0.0.1:1300 --user amigo
```

Digite a mesma senha. Agora, no celular:

```text
/key amigo
/msg amigo oi do termux pela internet
```

O PC recebe a mensagem. Os dois lados mostram a mesma **fingerprint** — compare
por chamada de voz/vídeo (ou olhando as duas telas). Para responder no PC:

```text
/msg dudu oi, recebido!
```

### Alternativa para levar o `client.py` ao celular: GitHub

Se você já tiver enviado os arquivos atualizados para o GitHub (veja
[Atualizando o GitHub](#atualizando-o-github)), no Termux:

```bash
pkg install -y git
git clone https://github.com/duduzingamerkawaii-dev/Red-message.git
cd Red-message
python client.py --server bore.pub:45678
```

Enquanto o repositório no GitHub ainda estiver com a versão antiga, use o
`http.server` do Terminal 3.

### Para conversar com um amigo em outro país

A outra pessoa precisa do `client.py` atualizado (o mesmo arquivo), Python e
`cryptography`:

- **PC (Windows/Linux/macOS):**
  ```bash
  pip install cryptography
  python client.py --server bore.pub:45678
  ```
- **Android (Termux):**
  ```bash
  pkg install python python-cryptography
  python client.py --server bore.pub:45678
  ```

Regras da conversa:

1. Os dois precisam estar online **ao mesmo tempo** (não há fila de mensagens offline).
2. A senha é a mesma para todos (`RED_PASSWORD` definida no servidor).
3. **Só um lado** roda `/key <nome_do_outro>` — o outro responde sozinho.
4. Comparem a fingerprint por chamada de voz/vídeo antes de confiar na sessão.
5. Seu PC precisa ficar ligado e o Terminal 1 e o Terminal 2 abertos. Se reiniciar o
   bore, a porta muda e vocês precisam usar o novo endereço.

---

## Atualizando o GitHub

A pasta local não é um clone git, então o repositório no GitHub ainda está com a
versão antiga até você enviar os arquivos novos. O jeito mais simples, sem instalar
nada:

1. Abra https://github.com/duduzingamerkawaii-dev/Red-message
2. **Add file → Upload files**
3. Arraste os arquivos atualizados da pasta do projeto:
   `client.py`, `server.py`, `README.md`, `requirements.txt`, `Dockerfile`,
   `fly.toml` (e `.gitignore`, se aparecer).
4. **Commit changes**.

Depois disso o clone no Termux e em qualquer outra máquina já pega a versão nova.

---

## Comandos do cliente

| Comando | O que faz |
|---------|-----------|
| `/key <usuario>` | Troca as chaves públicas e estabelece a sessão segura (o outro lado responde sozinho) |
| `/msg <usuario> <texto>` | Envia uma mensagem cifrada |
| `/fp <usuario>` | Mostra a fingerprint da sessão para conferir contra MITM |
| `/online` | Lista quem está conectado |
| `/hist [usuario]` | Mostra o histórico local (de todos ou só de um contato) |
| `/help` | Mostra a ajuda |
| `/sair` | Fecha o programa |

O cliente também aceita:

```bash
python client.py --server host:porta --user seu_nome
```

Variáveis de ambiente: `RED_SERVER` (endereço do servidor), `RED_PASSWORD` (senha).

---

## Solução de problemas

| Problema | Causa provável / solução |
|----------|--------------------------|
| `ModuleNotFoundError: No module named 'cryptography'` | No PC: `pip install -r requirements.txt`. No Termux: `pkg install python-cryptography` (não use pip). |
| `Não foi possível conectar a bore.pub:...` | O Terminal 1 (servidor) ou o Terminal 2 (bore) foi fechado, ou a porta mudou. Reinicie os dois e use o endereço novo. |
| `curl: (7) Failed to connect` no Termux | IP errado, celular fora do mesmo Wi-Fi, ou firewall do Windows bloqueando o Python. Confira o `ipconfig` e permita o Python em redes privadas. |
| `está offline — a mensagem não foi entregue` | O destinatário não está conectado ou digitou o nome errado. Os dois precisam estar online. |
| `Não consegui decifrar a mensagem...` | A chave está desatualizada (alguém reconectou). Rode `/key <usuario>` de novo. |
| As fingerprints são diferentes | **Pare:** pode haver um intermediário (MITM). Confira por chamada de voz, reconecte e troque chaves de novo. |
| O Android fecha o Termux | Rode `termux-wake-lock` e desative a otimização de bateria para o Termux nas configurações do Android. |
| `Nome '...' já está em uso` | Escolha outro nome de usuário. |
| `Senha do servidor incorreta` | Use a mesma senha definida em `$env:RED_PASSWORD` no Terminal 1. |

Dica: para ver o log do servidor sem expor mensagens, ele mostra apenas
`[>] alice -> bob (pacote cifrado encaminhado)` — o conteúdo nunca passa por lá em texto puro.

---

## Outras formas de ficar online

### Tailscale (mais privado, sem expor porta pública)

O [Tailscale](https://tailscale.com/) cria uma rede privada criptografada
(WireGuard) entre o PC e o celular. Funciona no 4G/5G e esconde também os metadados.

1. Instale o Tailscale no **PC** e no **Android** e entre na mesma conta (plano
   pessoal gratuito).
2. No PC, inicie o servidor com senha (Terminal 1 acima).
3. No PC, veja o IP da tailnet:
   ```powershell
   tailscale ip -4
   ```
   (algo como `100.64.x.y`).
4. No Termux:
   ```bash
   python client.py --server 100.64.x.y:1300
   ```

Não precisa de bore nem de abrir porta no roteador. O IP `100.x.y.z` não muda.

### VPS (servidor sempre online, sem depender do seu PC)

Qualquer VPS Linux com IP público (por exemplo, Oracle Cloud Always Free). O
servidor não tem dependências: basta Python 3 ou Docker.

```bash
# na VPS, dentro do projeto
sudo ufw allow 1300/tcp          # e libere a porta 1300 no firewall do painel da nuvem

# opção com Docker (fica rodando e reinicia sozinho)
docker build -t red-message .
docker run -d --name red-message --restart unless-stopped \
  -p 1300:1300 -e RED_PASSWORD="uma-senha-forte" red-message

# ou sem Docker
RED_PASSWORD="uma-senha-forte" python3 server.py
```

Seu amigo roda:

```bash
python client.py --server IP_DA_VPS:1300
```

### Fly.io (container sempre online, pede cartão)

O projeto inclui `Dockerfile` e `fly.toml`. O plano gratuito atual dá US$ 5 de
crédito por mês após cadastrar cartão; máquina de 256 MB + IPv4 dedicado (~US$ 2/mês)
costuma caber nesse crédito — confira os preços atuais.

```powershell
# 1. Instale o flyctl: https://fly.io/docs/flyctl/install/
fly auth signup                  # ou: fly auth login

# 2. Escolha um nome único e edite a linha app = "..." no fly.toml
fly apps create seu-nome-unico

# 3. Senha do servidor (fica como secret no Fly, não no repositório)
fly secrets set RED_PASSWORD="uma-senha-forte"

# 4. IPs públicos (TCP puro precisa de IPv4 dedicado)
fly ips allocate-v4
fly ips allocate-v6

# 5. Publique
fly deploy
```

Depois:

```bash
python client.py --server seu-nome-unico.fly.dev:1300
```

---

## Segurança e limitações

- **E2EE de verdade:** X25519 + HKDF-SHA256 + AES-256-GCM com *nonce* aleatório e
  AAD de remetente/destinatário. O servidor só vê pacotes cifrados.
- **Fingerprint anti-MITM:** é mostrada automaticamente e por `/fp`. A comparação
  por outro canal (voz/vídeo/pessoal) é **manual**; sem ela, um servidor/relay
  malicioso poderia se colocar no meio.
- **Use `RED_PASSWORD`** em endereço público (bore/VPS). Ela impede estranhos de
  usar o servidor; não substitui a E2EE e não esconde metadados.
- **Metadados:** em TCP puro, quem opera o servidor/relay vê quem está online, com
  quem fala e quando (não vê o conteúdo). Para esconder isso, use Tailscale/VPN.
- **Chaves novas a cada execução:** rode `/key` uma vez por sessão (só um lado).
  Não há *ratchet* por mensagem nem fila offline.
- **Histórico local:** `chat_history.db` é salvo em texto puro no seu computador/
  celular.
- **Sem cadastro:** quem tem a senha pode usar qualquer nome livre; a fingerprint
  diferente denuncia se alguém tentar se passar pelo seu amigo.
- Projeto **educacional**, não auditado; não recomendado para cenários de alto risco.

---

## Como a criptografia funciona (resumo)

| Etapa | O que acontece |
|-------|----------------|
| 1 | Cada cliente gera um par de chaves **X25519** ao iniciar. |
| 2 | `/key <usuario>` envia a chave pública (hex) via servidor; o outro lado responde automaticamente com a dele. |
| 3 | Cada lado calcula o mesmo segredo (ECDH) e deriva uma chave AES-256 com **HKDF-SHA256**, amarrada aos dois nomes de usuário. |
| 4 | Cada mensagem é cifrada com **AES-256-GCM** (nonce de 12 bytes + AAD remetente/destinatário). |
| 5 | O destinatário decifra e salva no histórico local. |

O protocolo entre cliente e servidor é **JSON por linha (NDJSON)** — cada mensagem
termina com `\n` —, então funciona bem com a latência da internet e não sofre com
mensagens cortadas/grudadas no TCP.

---

## Estrutura do projeto

```
Red-message/
├── client.py        # Cliente: interface, criptografia e histórico local
├── server.py        # Servidor "carteiro": roteia pacotes cifrados
├── requirements.txt # Dependência do cliente (cryptography)
├── Dockerfile       # Para hospedar o servidor em container/VPS/Fly.io
├── fly.toml         # Modelo de deploy no Fly.io
├── README.md
└── LICENSE
```

Variáveis do servidor: `RED_HOST` (padrão `0.0.0.0`), `RED_PORT` (padrão `1300`),
`RED_PASSWORD` (vazio = servidor aberto).

---

## Roadmap

- [x] Troca de chaves X25519
- [x] Cifra AES-256-GCM
- [x] Histórico local em SQLite (recebidas e enviadas)
- [x] Servidor com múltiplos clientes simultâneos
- [x] Verificação de *fingerprint* das chaves (anti-MITM)
- [x] Enquadramento de mensagens (NDJSON) e configuração para internet (VPS/túnel/Tailscale)
- [x] Senha opcional de acesso ao servidor
- [ ] Cifrar o histórico em repouso
- [ ] Suporte a Tor (`.onion`)
- [ ] Mensagens offline (fila no servidor)
- [ ] Interface gráfica
- [ ] Testes automatizados no repositório

---

## Contribuindo

1. Faça um *fork* do projeto
2. Crie uma branch: `git checkout -b minha-feature`
3. Faça o *commit*: `git commit -m "feat: minha feature"`
4. Envie: `git push origin minha-feature`
5. Abra um *Pull Request*

---

## Licença

Distribuído sob a licença **MIT**. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

---

## Autor

**duduzingamerkawaii-dev**

- GitHub: [@duduzingamerkawaii-dev](https://github.com/duduzingamerkawaii-dev)

<p align="center">Feito com Python e muito café.</p>
