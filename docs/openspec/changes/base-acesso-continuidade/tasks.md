# Tasks

## 1. Agente Backend — Fundação, Autenticação Institucional e Sessões

- [x] 1.1 Inicializar o projeto `backend/` com `uv` (`pyproject.toml`, `uv.lock`, `.env.example`), FastAPI, SQLAlchemy 2.x, Pydantic Settings, driver SQLite (com modo `WAL`) e `pytest`; verificar que `uv run pytest` executa e `GET /api/v1/health` responde `200 OK`.
- [x] 1.2 Implementar configurações centrais em `backend/app/core/` (leitura de `.env`, segredo JWT, tempo de expiração, domínios institucionais aceitos, CORS e logging) e conexão/sessão SQLAlchemy em `backend/app/connections/database/`; verificar com teste unitário que o banco SQLite é inicializado e reconecta corretamente.
- [ ] 1.3 Implementar os modelos ORM `User` e `Session` em `backend/app/models/` e a interface `AuthProvider` + `LocalInstitutionalAuthProvider` (hash seguro de senha + JWT) em `backend/app/security/auth/` e dependências RBAC (`get_current_user`, `require_role`) em `backend/app/security/permissions/`; verificar com testes unitários cobrindo hash, emissão/expiração de JWT e validação de domínios UTFPR.
- [ ] 1.4 Implementar schemas Pydantic (`requests/` e `responses/`), serviços (`services/`) e rotas (`api/routes/`) de autenticação (`POST /api/v1/auth/register`, `POST /api/v1/auth/login`, `GET /api/v1/auth/me`) e script CLI de seed para conta `professor`; verificar com testes de integração (`pytest`) cobrindo cadastro `@alunos.utfpr.edu.br`, rejeição de domínio externo, bloqueio de escalonamento de papel, login válido/inválido e `/auth/me`.
- [ ] 1.5 Implementar schemas, serviços e rotas de sessões de aula (`POST /api/v1/sessions`, `GET /api/v1/sessions`, `GET /api/v1/sessions/join/{join_code}`, `PATCH /api/v1/sessions/{session_id}/close`); verificar com testes de integração (`pytest`) cobrindo geração de `join_code` único, entrada de estudante autenticado, rejeição de código inválido/sessão encerrada e encerramento restrito ao professor criador.

## 2. Agente QA Backend — Segurança, Controle de Acesso e Exportação de Contrato

- [ ] 2.1 Executar revisão e adicionar testes adversariais em `backend/tests/integration/` validando: acesso sem token (`401`), token adulterado/expirado (`401`), estudante tentando criar/encerrar sessão (`403`), professor tentando encerrar sessão de outro professor (`403`), tentativa de injetar `role=professor` no cadastro e ausência de `password_hash` em todas as respostas; verificar que toda a suíte `uv run pytest` passa sem falhas.
- [ ] 2.2 Validar os metadados do SwaggerUI (`/docs`) e exportar o contrato validado `app.openapi()` para `docs/contracts/api/openapi.json` acompanhado de resumo curto em `docs/contracts/api/base-acesso-continuidade.md`; verificar que o JSON gerado é válido e lista todos os endpoints de autenticação e sessões.

## 3. Agente Frontend — Casca Responsiva, Cliente Axios e Fluxos de Acesso/Sessão

- [ ] 3.1 Inicializar `frontend/` (Vite + React + TypeScript + React-Router + TailwindCSS + shadcn/ui + Axios) respeitando a estrutura de `frontend/README.md` (`src/routes/`, `src/layouts/`, `src/pages/`, `src/components/`, `src/services/`, `src/hooks/`, `src/types/`); verificar que `npm run build` e a checagem TypeScript (`tsc --noEmit`) passam sem erros.
- [ ] 3.2 Implementar tipagens em `src/types/` alinhadas a `docs/contracts/api/openapi.json` e instância centralizada do Axios em `src/services/api.ts` com timeout configurável, request interceptor (Bearer JWT) e response interceptor (normalização de `NETWORK_ERROR`/timeout e tratamento de `401`); verificar com testes unitários cobrindo anexação do token e normalização de falha de rede.
- [ ] 3.3 Implementar serviços `authService` e `sessionService`, contexto/hook de autenticação com restauração via `GET /api/v1/auth/me` ao recarregar a página (US03) e guards de rota no React-Router (`student` vs `professor`); verificar que recarregar a página mantém a sessão autenticada e bloqueia rotas protegidas sem token.
- [ ] 3.4 Implementar telas responsivas com componentes shadcn/ui: Login, Cadastro Institucional (com aviso de domínio `@alunos.utfpr.edu.br`), Home do Estudante (entrar em sessão por `join_code` + tela base da sessão), e Home do Professor (criar sessão, exibir `join_code` copiável, listar e encerrar sessões), todas com estados explícitos de envio pendente e erro de rede preservando os dados digitados (US01, US02, US03); verificar que build e testes de componente passam.

## 4. Agente QA Frontend — Validação Visual, UX, Responsividade e Resiliência de Rede

- [ ] 4.1 Validar o fluxo ponta a ponta com backend e frontend rodando juntos em viewport desktop e mobile (ex.: 375px e 1280px): cadastro de estudante, login, criação de sessão pelo professor, entrada do estudante via `join_code`, recarregamento da página (US03) e encerramento da sessão; registrar evidências de que não há quebra de layout horizontal.
- [ ] 4.2 Validar acessibilidade básica (navegação por teclado `Tab`/`Enter`, foco visível, rótulos em inputs, área clicável em toque — US01) e simular queda de rede/timeout (US02) confirmando mensagem clara de erro, preservação dos campos preenchidos e botão de nova tentativa funcional.
