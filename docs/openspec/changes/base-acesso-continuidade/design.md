# Design

## Context

Veja `proposal.md` para a motivação e escopo do Marco 1.2 (Base de acesso e continuidade — US01, US02, US03). O repositório hoje possui apenas o esqueleto de diretórios definido nos `README.md` de `backend/`, `frontend/` e `docs/`. Esta mudança estabelece a fundação executável e testada sobre a qual a change `modulo-participacao` será construída.

## Goals / Non-Goals

**Goals:**
- Inicializar `backend/` (Python + FastAPI + `uv`) e `frontend/` (React + React-Router + TypeScript + TailwindCSS + shadcn/ui + Axios) respeitando a convenção de diretórios do monorepo.
- Isolar a autenticação institucional atrás de uma interface `AuthProvider` em `backend/app/security/auth/` com implementação local baseada em e-mail UTFPR + hash seguro + JWT.
- Persistir usuários e sessões em SQLite via SQLAlchemy ORM, mantendo o acoplamento ao banco isolado em `app/connections/database/`.
- Exportar o contrato OpenAPI gerado pelo FastAPI para `docs/contracts/api/openapi.json` antes da implementação do frontend.
- Estruturar o desenvolvimento em pipeline linear de agentes para reduzir contexto e eliminar retrabalho com mocks.

**Non-Goals:**
- Integração com SSO/LDAP/OAuth oficial da TI da UTFPR neste MVP (apenas preparar a interface `AuthProvider`).
- Implementação de dúvidas anônimas, votos e estados (pertencem à change `modulo-participacao`).
- Servidor de banco de dados externo (PostgreSQL) ou WebSockets nesta etapa.

## Decisions

### 1. Autenticação própria atrás de `AuthProvider` (em vez de SSO real da UTFPR)
- **Escolha:** Implementar `AuthProvider` (Protocol/ABC) em `app/security/auth/` com `LocalInstitutionalAuthProvider` validando `@alunos.utfpr.edu.br` para autocadastro (`role = student`) e permitindo criação de contas `professor` (`@utfpr.edu.br`) via script de seed/CLI administrativo. Senhas usam hash seguro (Argon2 ou bcrypt) e sessões HTTP usam JWT Bearer com expiração configurável via `.env`.
- **Alternativa considerada:** Integração direta com SSO/OAuth da UTFPR desde o dia 1.
- **Motivo:** Elimina dependência externa da TI da UTFPR (mitigando Risco R1 de prazo) e permite plugar OAuth/SSO depois trocando apenas a implementação do `AuthProvider`, sem alterar rotas ou regras de negócio.

### 2. Persistência com SQLite + SQLAlchemy ORM (em vez de PostgreSQL imediato)
- **Escolha:** SQLAlchemy 2.x com SQLite em arquivo local (`DATABASE_URL` via `.env` em `app/core/config/`), com as tabelas `users` e `sessions` em `app/models/`.
- **Alternativa considerada:** PostgreSQL em container Docker ou banco gerenciado em nuvem.
- **Motivo:** Zero custo operacional e configuração instantânea para validação em sala e execução por agentes. Como o acesso passa pelo ORM, migrar para PostgreSQL exige apenas alterar `DATABASE_URL` e driver.

### 3. Separação estrita entre `models/` e `schemas/` + exportação de contrato OpenAPI
- **Escolha:** Toda entrada e saída HTTP passa por Pydantic em `app/schemas/requests/` e `app/schemas/responses/`. Nenhum campo sensível (`password_hash`) existe em response schemas. Após o QA de backend aprovar o módulo, um comando determinístico exporta `app.openapi()` para `docs/contracts/api/openapi.json`.
- **Alternativa considerada:** Criar um agente separado para documentar Swagger/Markdown manualmente e desenvolver o frontend em paralelo com mocks.
- **Motivo:** O FastAPI já gera OpenAPI/SwaggerUI automaticamente (`/docs` e `/openapi.json`). Executar Backend → QA Backend → Frontend elimina retrabalho de refatoração de mocks e economiza tokens.

### 4. Cliente HTTP centralizado no frontend com Axios + Interceptors
- **Escolha:** Instância única do Axios em `frontend/src/services/api.ts` com `timeout` explícito (adequado para conexão limitada — US02):
  - **Request interceptor:** injeta `Authorization: Bearer <token>`.
  - **Response interceptor:** normaliza erros de rede/timeout (`NETWORK_ERROR`) e redireciona/limpa sessão em `401 Unauthorized`, permitindo que a UI preserve o texto digitado e informe claramente quando uma ação não foi confirmada (US02/US03).
- **Alternativa considerada:** `fetch` espalhado em componentes.
- **Motivo:** Segue `frontend/README.md` (centralização em `src/services/`) e garante tratamento uniforme de conectividade e autenticação em todas as telas.

### 5. Estrutura de endpoints da fundação (REST)
- `POST /api/v1/auth/register` — autocadastro de estudante (`@alunos.utfpr.edu.br`, sempre `role=student`).
- `POST /api/v1/auth/login` — autenticação institucional, retorna `{ access_token, token_type, user }`.
- `GET /api/v1/auth/me` — retorna perfil mínimo do usuário autenticado (`id`, `email`, `role`).
- `POST /api/v1/sessions` — `[professor]` cria sessão ativa e gera `join_code` único (ex.: 6 caracteres alfanuméricos sem ambiguidade visual como `0/O`, `1/I`).
- `GET /api/v1/sessions` — `[professor]` lista suas sessões.
- `GET /api/v1/sessions/join/{join_code}` — `[autenticado]` valida código e retorna metadados da sessão ativa (ou indica encerrada).
- `PATCH /api/v1/sessions/{session_id}/close` — `[professor criador]` encerra sessão (`is_active = false`).
- `GET /api/v1/health` — verificação leve de saúde da API.

### 6. Orquestração linear de agentes para execução
Para manter o contexto pequeno e economizar limite de uso de modelos de IA, esta change será executada em 4 etapas sequenciais:
1. **Agente Backend (Auth + Sessões):** inicializa `backend/`, implementa banco, `AuthProvider`, RBAC, rotas de auth/sessões e testes unitários/integração (`pytest`).
2. **Agente QA Backend (Segurança):** executa auditoria e testes adversariais focados em autenticação, escalonamento de privilégio, vazamento de credenciais e isolamento entre professores; ao aprovar, exporta `docs/contracts/api/openapi.json`.
3. **Agente Frontend (Base + Axios):** inicializa `frontend/` (React + React-Router + Tailwind + shadcn/ui + Axios) integrando diretamente contra o backend validado e o `openapi.json`, sem mocks descartáveis.
4. **Agente QA Frontend (Visual e UX):** valida responsividade desktop/mobile, navegação por teclado/toque (US01), estados de carregamento e simulação de erro/timeout de rede (US02/US03).

## Risks / Trade-offs

- **[Vazamento de token JWT no navegador (XSS)]** → Manter validação rigorosa de entrada, sem renderização de HTML cru (`dangerouslySetInnerHTML`), tokens com expiração curta compatível com o período da aula e logout explícito.
- **[Concorrência de escrita no SQLite sob picos]** → Ativar modo `WAL` (Write-Ahead Logging) e `busy_timeout` no SQLite, mais do que suficiente para turmas de graduação (~40–80 estudantes simultâneos).
- **[Usuários esquecendo senha local na validação em sala]** → Fornecer script de seed simples para preparar conta da professora (e contas de teste) antes da validação da disciplina.
- **[Divergência de contrato entre backend e frontend]** → Como o frontend só inicia após o QA Backend aprovar e exportar `openapi.json`, o contrato real já estará estabilizado.
