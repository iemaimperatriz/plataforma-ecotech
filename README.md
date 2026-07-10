# Plataforma Ecotech

Projeto Flask baseado na PRD da plataforma Ecotech, com foco em descarte de lixo eletronico, pontuacao por descarte e paineis por perfil (usuario e administrador).

## Stack
- Flask
- Flask-SQLAlchemy
- Flask-Migrate
- Flask-Login
- Flask-WTF
- SQLite (dev) / PostgreSQL (prod)

## Arquitetura
Estrutura baseada em camadas:
- `src/presentation`: rotas, formularios, templates e arquivos estaticos
- `src/application`: casos de uso
- `src/domain`: entidades e contratos
- `src/infrastructure`: banco, configuracoes e adaptadores
- `src/shared`: utilitarios compartilhados

## Como executar
1. Crie e ative um ambiente virtual.
2. Instale dependencias:
   - `pip install -r requirements-dev.txt`
3. Copie `.env.example` para `.env` e ajuste variaveis se necessario.
4. Execute migracoes:
   - `flask --app run.py db upgrade`
5. Popule dados iniciais:
   - `flask --app run.py ecotech-seed`
6. Rode a aplicacao:
   - `python run.py`

Aplicacao disponivel em `http://127.0.0.1:5000`.

## Credenciais iniciais
- Admin: `admin@ecotech.local`
- Senha: `admin123`

## Funcionalidades implementadas
- Cadastro e login
- Protecao de rotas por perfil
- Dashboard com sidebar a esquerda
- CRUD de itens (admin)
- CRUD de pontos de descarte com mapa (admin)
- CRUD de usuarios com ativacao/desativacao (admin)
- Registro de descarte com geolocalizacao e pontos proximos (usuario)
- Perfil do usuario e consulta de pontuacao acumulada

## Testes
- Executar testes:
   - `python -m pytest -q`
