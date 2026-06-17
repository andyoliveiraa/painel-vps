# VPS BOT Disc

VPS BOT Disc é um painel de gerenciamento moderno e elegante focado na hospedagem de bots do Discord e websites, rodando diretamente na sua VPS com Windows 10. Inspirado em plataformas como Discloud, o painel foi construído em Python (FastAPI) e oferece uma interface UI com design "Glassmorphism", totalmente em tema escuro com detalhes roxos.

## Recursos
- **Setup Automático:** Defina um domínio principal para gerar subdomínios automaticamente (`seubot.seudominio.com`).
- **Gerenciador de Bots:** Suporte para rodar e gerenciar scripts em Python ou Node.js em segundo plano usando os recursos do próprio Windows.
- **Upload Simplificado:** Envie um arquivo `.zip` com o código-fonte direto pelo painel e gerencie os processos (Start, Stop, Restart).
- **Log Viewer:** Veja os logs em tempo real do seu bot pelo painel web, tudo integrado sem precisar acessar o CMD.
- **Integração com Reverse Proxy:** O painel pode gerar configurações do Caddyfile para expor as portas corretamente com HTTPS (Cadeado Verde).

## Pré-requisitos (Windows 10 VPS)
- **Python 3.9+** instalado (Adicionado ao `PATH`).
- **Node.js** (Opcional, mas necessário caso queira rodar bots feitos em Javascript/Typescript).
- **Caddy Server** (Opcional, mas altamente recomendado para subdomínios automáticos e HTTPS).

## Instalação

1. Clone o repositório para a sua máquina ou VPS:
   ```bash
   git clone https://github.com/seu-usuario/painel-vps.git
   cd painel-vps
   ```

2. Crie e ative um ambiente virtual:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```

3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

## Como Rodar

Para iniciar o painel web, rode o servidor Uvicorn:
```bash
python -m uvicorn main:app --port 8000 --reload
```

Acesse o painel no navegador em `http://localhost:8000`. No primeiro acesso, você será redirecionado para a tela de **Setup**, onde vai definir o seu **Domínio Base** (Ex: `seudominio.com`) e a sua **Senha de Administrador**.

## Integrando com Caddy (HTTPS + Subdomínios Automáticos)

O painel gera um arquivo de configuração `Caddyfile` dentro do diretório principal, contendo os mapeamentos automáticos de cada aplicação (`app.seudominio.com` -> `localhost:PORTA`). 
Para que o seu domínio realmente funcione e aponte para a máquina, você precisará:
1. Ter acesso às zonas de DNS do seu provedor (Cloudflare, Hostinger, Registro.br, etc).
2. Criar um registro DNS do tipo **A** (com nome `*`) apontando para o IP público da sua VPS.
3. Instalar o **Caddy Server** no seu Windows e rodá-lo utilizando o `Caddyfile` gerado pelo projeto. O painel se encarrega de dar o comando para o Caddy recarregar automaticamente sempre que um novo app ou site for criado com uma porta.

## Estrutura do Projeto

- `main.py`: Código principal, rotas da API e endpoints do painel (FastAPI).
- `database.py / models.py`: Configuração do banco de dados SQLite (`painel.db`).
- `process_manager.py`: Lógica para rodar e parar processos de bots usando o módulo `subprocess` do Python, controlando também a captura de logs via PID.
- `proxy_manager.py`: Cria e atualiza o `Caddyfile`.
- `templates/`: Interface HTML completa (Base, Dashboard, Tela de App e Setup).
- `static/css/style.css`: Arquivo de estilização completo.
- `apps/`: Diretório onde o código de cada app hospedado vai residir.

## Contribuição
Sinta-se livre para enviar um *Pull Request* para melhorar a ferramenta, arrumar bugs ou adicionar suporte nativo a outras linguagens de programação, como Java e Go.

---
Feito com 💜 para facilitar o deploy dos seus bots no Discord.
