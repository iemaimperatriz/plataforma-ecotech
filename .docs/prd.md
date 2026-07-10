# PRD - Plataforma Ecotech

## 1. Visão geral
A Plataforma Ecotech é uma solução para registro e controle de descarte de lixo eletrônico. O objetivo é permitir que usuários cadastrados entreguem seus resíduos em pontos específicos da cidade e recebam pontos por cada item descartado. Esses pontos poderão ser usados futuramente para troca por brindes ou descontos oferecidos por empresas parceiras.

## 2. Problema que a plataforma resolve
Hoje, o descarte correto de lixo eletrônico depende de organização, incentivo e rastreabilidade. A plataforma propõe centralizar o cadastro de usuários, o registro dos descartes e a pontuação associada a cada item, incentivando o comportamento sustentável.

## 3. Objetivos do produto
- Incentivar o descarte correto de lixo eletrônico.
- Permitir rastreabilidade dos descartes realizados pelos usuários.
- Criar um sistema de pontuação por item descartado.
- Oferecer uma área administrativa para gestão da plataforma.
- Preparar a base para futuras integrações com brindes e empresas parceiras.

## 4. Perfis de acesso
### 4.1 Administrador
Responsável pela gestão da operação da plataforma.

Funções:
- Cadastrar, editar e excluir itens que podem ser descartados.
- Definir a pontuação atribuída a cada item.
- Cadastrar pontos de descarte com localização no mapa.
- Cadastrar, editar, excluir e desabilitar usuários.
- Acompanhar a operação da plataforma.

### 4.2 Usuário
Pessoa cadastrada que registra descartes e acompanha seus pontos.

Funções:
- Registrar um descarte.
- Informar localização atual para encontrar pontos de descarte próximos.
- Editar seus dados cadastrais.
- Visualizar sua pontuação.

## 5. Jornada principal do usuário
1. O usuário realiza cadastro na plataforma.
2. Faz login e é direcionado para seu painel.
3. Ao iniciar o registro de descarte, informa sua localização atual.
4. O sistema exibe no mapa os pontos de descarte mais próximos dessa localização.
5. O usuário registra um descarte em um ponto específico.
6. Recebe a pontuação correspondente ao item descartado.
7. Acompanha sua pontuação acumulada na plataforma.

## 6. Jornada do administrador
1. O administrador acessa a plataforma com seu login.
2. É direcionado para o painel administrativo.
3. Gerencia os itens descartáveis e suas respectivas pontuações.
4. Cadastra e atualiza pontos de descarte informando a localização no mapa.
5. Gerencia usuários cadastrados.
6. Pode desabilitar contas quando necessário.

## 7. Funcionalidades do MVP
### 7.1 Autenticação e acesso
- Cadastro de usuários.
- Login de usuários e administradores.
- Redirecionamento para o painel correto conforme o perfil.
- Proteção de rotas por perfil de acesso.
- Bloqueio de acesso a rotas não autorizadas para o perfil autenticado.

### 7.1.1 Estrutura do painel
- O painel deve possuir sidebar fixa à esquerda com os menus de navegação do perfil autenticado.
- A área principal do painel deve exibir um dashboard com estatísticas relevantes ao perfil.

### 7.2 Gestão de itens descartáveis
- Cadastro de itens.
- Edição de itens.
- Exclusão de itens.
- Definição de pontuação por item.

### 7.3 Gestão de usuários
- Cadastro de usuários.
- Edição de usuários.
- Exclusão de usuários.
- Desabilitação de usuários.

### 7.4 Gestão de pontos de descarte
- Cadastro de pontos de descarte.
- Edição e exclusão de pontos de descarte.
- Seleção da localização de cada ponto no mapa.
- Salvamento da localização (latitude e longitude) de cada ponto.

### 7.5 Registro de descarte
- Sistema solicita a localização atual do usuário no momento do descarte.
- Sistema exibe no mapa os pontos de descarte próximos da localização informada.
- Usuário registra um descarte.
- Sistema associa a pontuação ao item descartado.
- Pontuação é adicionada ao saldo do usuário.

### 7.6 Consulta de pontuação
- Usuário visualiza sua pontuação acumulada.

## 8. Requisitos funcionais
- O sistema deve permitir autenticação de usuários.
- O sistema deve diferenciar perfis de acesso entre administrador e usuário.
- O sistema deve proteger rotas com base no perfil autenticado.
- O sistema não deve permitir que um perfil acesse rotas que pertencem a outro perfil.
- O painel deve apresentar sidebar à esquerda com menus de navegação.
- O dashboard deve apresentar estatísticas resumidas para apoiar o acompanhamento da operação.
- O administrador deve conseguir gerenciar itens descartáveis.
- O administrador deve conseguir cadastrar, editar e excluir pontos de descarte.
- O sistema deve permitir ao administrador informar a localização de cada ponto no mapa.
- O sistema deve salvar a localização geográfica de cada ponto de descarte.
- O administrador deve conseguir gerenciar usuários.
- O usuário deve conseguir registrar descartes.
- O sistema deve solicitar a localização atual do usuário durante o registro de descarte.
- O sistema deve exibir no mapa os pontos de descarte próximos da localização do usuário.
- O sistema deve calcular e atribuir pontos com base no item descartado.
- O usuário deve conseguir consultar sua pontuação.
- Após o login, cada perfil deve ser direcionado para seu painel correspondente.

## 9. Requisitos não funcionais
- A aplicação deve ser desenvolvida com Flask.
- O banco de dados deve usar SQLite em desenvolvimento.
- O banco de dados deve usar PostgreSQL em produção.
- A interface deve usar HTML5, CSS3 e JavaScript.
- Os ícones da plataforma devem usar Font Awesome.
- O sistema deve aplicar controle de acesso por perfil em todas as rotas protegidas.
- A identidade visual da plataforma deve ter o verde folha como cor principal, alinhado ao tema de sustentabilidade.
- O sistema deve ser 100% responsivo, garantindo usabilidade em desktop, tablet e smartphone.
- O sistema deve seguir arquitetura limpa, com separação clara de responsabilidades entre camadas.

## 10. Regras de negócio
- Cada item descartável deve possuir uma pontuação específica.
- A pontuação deve ser definida pela gestão da plataforma.
- Cada ponto de descarte deve possuir uma localização única registrada no mapa.
- A localização do ponto de descarte deve ser persistida para uso em consultas futuras.
- Durante o registro de descarte, os pontos exibidos no mapa devem ser os mais próximos da localização atual do usuário.
- O saldo de pontos do usuário deve ser atualizado a cada descarte registrado.
- Usuários desabilitados não devem conseguir acessar a plataforma.
- Rotas administrativas devem ser acessíveis apenas por administradores autenticados.
- Rotas exclusivas do usuário devem ser acessíveis apenas por usuários autenticados.

## 11. Estrutura de telas esperada
### 11.1 Área do usuário
- Login
- Cadastro
- Painel do usuário com sidebar à esquerda
- Dashboard do usuário com estatísticas de pontuação e descartes
- Tela de registro de descarte
- Mapa de pontos de descarte próximos
- Tela de edição de dados
- Tela de visualização de pontuação

### 11.2 Área administrativa
- Login
- Painel admin com sidebar à esquerda
- Dashboard admin com estatísticas da plataforma
- Gestão de itens
- Gestão de pontos de descarte (mapa)
- Gestão de usuários

### 11.3 Estrutura visual de autenticação
- A tela de login deve ter layout em duas colunas.
- A coluna da esquerda deve apresentar os benefícios da plataforma.
- A coluna da direita deve apresentar o formulário de login.
- A tela de registro inicial deve seguir o mesmo formato visual da tela de login.
- Em dispositivos móveis, as colunas devem se reorganizar mantendo legibilidade e usabilidade.

## 12. Tecnologias
- Flask
- SQLite para desenvolvimento
- PostgreSQL para produção
- HTML5
- CSS3
- JavaScript
- Font Awesome

## 13. Critérios de sucesso
- Usuários conseguem se cadastrar e acessar a plataforma.
- Descartes podem ser registrados com atribuição de pontos.
- Usuários conseguem visualizar no mapa os pontos de descarte mais próximos da sua localização atual.
- Administradores conseguem manter itens e usuários organizados.
- Usuários conseguem acompanhar sua pontuação com clareza.

## 14. Fora de escopo neste momento
- Sistema de troca de pontos por brindes.
- Sistema de desconto com empresas parceiras.
- Relatórios analíticos avançados.

## 15. Observações
Este documento foi elaborado com base nas informações disponíveis no brain-dump e deve ser atualizado conforme novas regras de negócio, fluxos e integrações forem definidos.

## 16. Critérios de aceite técnicos - geolocalização no descarte
- Ao iniciar o registro de descarte, o sistema deve solicitar permissão de localização ao usuário.
- Com permissão concedida e localização disponível, o mapa deve exibir os pontos de descarte ordenados por proximidade.
- Se a permissão de localização for negada, o sistema deve informar que não foi possível obter a localização atual e oferecer fallback manual.
- O fallback manual deve permitir informar endereço, bairro ou CEP para centralizar o mapa e listar pontos próximos.
- Se o GPS estiver indisponível, em timeout ou com erro de leitura, o sistema deve exibir mensagem clara e permitir tentar novamente.
- Quando não houver pontos próximos para a localização informada, o sistema deve comunicar essa condição sem bloquear o registro e permitir busca em outra região.
- A localização atual do usuário deve ser usada apenas para consulta de proximidade no fluxo de descarte.

## 17. Diretrizes de arquitetura
- A arquitetura deve separar responsabilidades em camadas (apresentação, aplicação, domínio e infraestrutura).
- Regras de negócio devem ficar concentradas na camada de domínio, sem dependência direta de frameworks.
- Casos de uso devem orquestrar o fluxo da aplicação e depender de interfaces, não de implementações concretas.
- A camada de infraestrutura deve conter integrações externas (banco de dados, serviços e adaptações técnicas).
- O código deve priorizar legibilidade, baixo acoplamento e alta coesão entre módulos.