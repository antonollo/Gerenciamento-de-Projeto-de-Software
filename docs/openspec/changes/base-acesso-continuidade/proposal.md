# Proposal

## Why

O projeto precisa entregar uma plataforma web enxuta para ampliar a participação em sala de aula na UTFPR, mas atualmente o repositório contém apenas a estrutura de diretórios sem fundação executável. Antes de construir o envio de dúvidas anônimas e a votação (Marco 1.3), é necessário estabelecer a base de acesso institucional, o gerenciamento de sessões de aula com persistência e uma interface web responsiva e resiliente a conexões limitadas (Marco 1.2 — US01, US02 e US03).

## What Changes

- Estruturar o backend executável em Python + FastAPI + `uv` com persistência em SQLite via SQLAlchemy e geração automática de contrato OpenAPI/SwaggerUI (exportado para `docs/contracts/api/`).
- Implementar autenticação institucional própria (`AuthProvider` + JWT + RBAC) validando domínios da UTFPR (`@alunos.utfpr.edu.br` e `@utfpr.edu.br`), diferenciando os papéis `student` e `professor` para impedir acesso externo caso códigos/links de sessão vazem.
- Implementar criação, consulta, entrada por código curto (`join_code`) e encerramento de sessões de aula com persistência no banco, garantindo continuidade após recarregamento ou reconexão (US03).
- Estruturar o frontend executável em React + React-Router + TypeScript + TailwindCSS + shadcn/ui com cliente HTTP centralizado via Axios (interceptors de JWT e tratamento padronizado de erros de rede/timeout), acessível em desktop e smartphone por teclado, mouse e toque (US01, US02).
- **Fora de escopo desta change:** envio de dúvidas anônimas, votação, alteração de estados de dúvidas (cobertos pela change seguinte `modulo-participacao`), agrupamento/LLM, painel analítico (Fase 1.4), moderação e políticas completas de LGPD (Fase 1.5).

## Capabilities

### New Capabilities

- `institutional-auth`: Cadastro, autenticação por e-mail institucional UTFPR, emissão/validação de JWT via interface `AuthProvider` e controle de acesso baseado em papéis (`student` e `professor`).
- `classroom-sessions`: Ciclo de vida de sessões de aula (criação e encerramento pelo professor, geração de `join_code`, entrada de estudantes autenticados e persistência da sessão ativa).
- `web-access-resilience`: Experiência web responsiva sem hardware dedicado (desktop e mobile, teclado/mouse/toque), consumo leve de dados e feedback explícito de conexão, confirmação e falha no cliente HTTP.

### Modified Capabilities

<!-- Nenhuma capability existente está sendo modificada; o inventário de specs do projeto está vazio. -->

## Impact

- **Backend (`backend/`):** inicialização do projeto `uv` (`pyproject.toml`, `uv.lock`), camadas `app/core/`, `app/connections/database/`, `app/security/` (`auth/` e `permissions/`), `app/models/` (`User`, `Session`), `app/schemas/`, `app/services/`, `app/api/` e suíte `tests/` (`pytest`).
- **Contratos (`docs/contracts/api/`):** exportação do esquema `openapi.json` validado pelo backend como fonte de verdade para a etapa de frontend.
- **Frontend (`frontend/`):** inicialização do projeto Vite + React + TypeScript + TailwindCSS + shadcn/ui + React-Router + Axios, rotas protegidas, telas de login/cadastro, painel inicial do professor (gerir sessões) e entrada de estudante na sessão.
- **Dependências externas:** nenhuma dependência bloqueante de SSO da TI da UTFPR ou servidor de banco de dados externo nesta etapa.
