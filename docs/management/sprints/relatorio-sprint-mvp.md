# Relatório de Sprint — Construção do MVP (Marcos 1.2 e 1.3)

**Projeto:** Solução TIC para Participação e Engajamento em Sala de Aula  
**Instituição / Disciplina:** UTFPR (Campus Cornélio Procópio) — Gerenciamento de Projeto de Software (2026/2)  
**Docente / Usuária-Chave:** Profa. Flávia B. Blum Haddad  
**Período de Execução Analisado:** 01/12/2026 a 04/12/2026

| Papel Scrum                                 | Integrante                    | RA      |
| :------------------------------------------ | :---------------------------- | :------ |
| **Product Owner (PO)**                      | Lucas de Lima Quaglia         | 2266466 |
| **Scrum Master (SM)**                       | Felipe de Almeida Bueno       | 2408759 |
| **Desenvolvedor (Backend, QA & Contratos)** | Antonio Gabriel Nunes Martins | 2865548 |
| **Desenvolvedor (Frontend & Testes de UI)** | João Vitor Angelim Nogueira   | 2503662 |

---

## 1. Planejamento da Sprint

### 1.1 Objetivo da Sprint e Alinhamento Estratégico

O planejamento desta Sprint teve como meta sair do repositório estrutural inicial para um **Produto Mínimo Viável (MVP) funcional, integrado ponta a ponta e testado**, capaz de operar em sala de aula real utilizando apenas os dispositivos pessoais dos estudantes e do docente (computadores e smartphones), sem exigir hardware dedicado nem expor a identidade dos alunos.

A definição do recorte da Sprint foi guiada diretamente pela **Matriz de Riscos do Projeto** (`docs/management/risks/Riscos.pdf`), priorizando a resposta aos riscos de maior severidade (`P × I`):

- **R1 — Escopo funcional maior que a capacidade no período da disciplina (`P × I = 0,28`, custo estimado `R\$ 1.150,80`):** mitigado pela priorização estrita dos Marcos **1.2 (Base de Acesso e Continuidade)** e **1.3 (Módulo de Participação)** do Roadmap, adiando funcionalidades não bloqueantes para o fluxo básico de aula (agrupamento semântico de tópicos e moderação avançada).
- **R2 — Falha no anonimato ou exposição indevida de dados (`P × I = 0,24`, custo estimado `R\$ 986,40`):** prevenido desde o desenho arquitetural pela coleta mínima de dados, restrição de acesso por domínio institucional da UTFPR e separação estrita entre modelos de banco de dados e contratos públicos de saída.
- **R4 — Limitações de conexão, dispositivos ou infraestrutura (`P × I = 0,10`):** endereçado pelo uso de tráfego puramente textual, sincronização por _polling_ leve em vez de conexões persistentes complexas e preservação local de dados em caso de falha de rede.
- **R5 — Requisitos ou decisões técnicas indefinidas gerando retrabalho (`P × I = 0,10`):** mitigado pela adoção de **Spec-Driven Development (SDD)** com **OpenSpec** (`docs/openspec/`), fechando propostas, decisões arquiteturais, critérios de aceitação (`Gherkin/SHALL`) e contratos OpenAPI antes da construção da interface.

### 1.2 Escopo Selecionado (EAP, User Stories e Estimativa de Esforço)

A partir do Product Backlog composto por 10 Histórias de Usuário (`US01` a `US10`) e estimado via **Planning Poker** (escala Fibonacci convertida em horas: `2 = 3h`, `3 = 5h`, `5 = 8h`, `8 = 12h`), foram selecionados para esta Sprint os pacotes de trabalho dos Marcos **1.2** e **1.3**, apoiados pelas atividades transversais de gestão (**1.1**):

| Pacote EAP      | Entrega / Atividade Planejada                                  | User Stories Vinculadas            | Pontos (Fibonacci) |                Esforço Estimado                |
| :-------------- | :------------------------------------------------------------- | :--------------------------------- | :----------------: | :--------------------------------------------: |
| **1.2.1**       | Garantir acesso web responsivo                                 | `US01`                             |         5          |                       8h                       |
| **1.2.2**       | Suportar conexão limitada                                      | `US02`                             |         5          |                       8h                       |
| **1.2.3**       | Preservar participações na sessão                              | `US03`                             |         8          |                      12h                       |
| **Marco 1.2**   | **Base de acesso e continuidade**                              | **`US01`, `US02`, `US03`**         |       **—**        |               **28h (subtotal)**               |
| **1.3.1**       | Enviar dúvida anônima                                          | `US04`, `US10` _(parcial)_         |         5          |                       8h                       |
| **1.3.2**       | Apoiar dúvidas por votação                                     | `US05`, `US10` _(parcial)_         |         5          |                       8h                       |
| **1.3.3**       | Exibir estado e feedback                                       | `US07`, `US02`                     |         3          |                       5h                       |
| **Marco 1.3**   | **Módulo de participação**                                     | **`US04`, `US05`, `US07`, `US10`** |       **—**        |               **21h (subtotal)**               |
| **1.1.1–1.1.3** | Gestão transversal (escopo, decisões e validação de artefatos) | Todas do MVP                       |     5 + 3 + 5      | _Transversal ao projeto (21h totais no ciclo)_ |

> **Total técnico estimado dos pacotes de desenvolvimento da Sprint (1.2 + 1.3):** **49 horas** (de um total de 137 horas do projeto completo).  
> **Itens mantidos no Product Backlog para fases posteriores:** Marco `1.4` (`US06` — Agrupamento de dúvidas semelhantes; `US08` — Painel de diagnóstico por tópicos), Marco `1.5` (`US09` — Moderação de contribuições inadequadas; `US10` complementar — Termos completos de regras e uso de dados) e Marco `1.6` (Validação em sala com usuários e entrega final).

### 1.3 Product Backlog e Quadro da Sprint no Trello

> **[ESPAÇO RESERVADO — QUADRO DO TRELLO (PLANEJAMENTO / PRODUCT BACKLOG & SPRINT BACKLOG)]**
>
> _Insira aqui a captura de tela atualizada ou o link do quadro Kanban no Trello demonstrando o Product Backlog (`US01` a `US10`) e os cartões selecionados para o Backlog da Sprint (Marcos 1.2 e 1.3)._
>
> - **Link do Quadro Trello:** `[inserir URL do Trello aqui]`
> - **Imagem sugerida:** `![Planejamento da Sprint no Trello](./imagens/trello-planejamento-sprint.png)`

### 1.4 Arquitetura e Estratégia de Execução Planejada

Para evitar divergência de integração entre os dois desenvolvedores e eliminar retrabalho com _mocks_ descartáveis, o design das duas changes OpenSpec definiu uma **pipeline linear orientada a contrato (_Contract-First_)** dividida em 4 etapas por módulo:

1. **Etapa 1 (Backend):** implementação de modelos SQLAlchemy/SQLite (`WAL`), autenticação institucional UTFPR isolada atrás de `AuthProvider` (Argon2 + JWT Bearer + RBAC), regras de negócio e endpoints REST no FastAPI.
2. **Etapa 2 (QA Backend & Contratos):** bateria de testes adversariais de segurança, concorrência e privacidade (garantindo ausência total de identificadores pessoais nas respostas JSON) seguida da exportação determinística de `docs/contracts/api/openapi.json`.
3. **Etapa 3 (Frontend):** construção da SPA em React + TypeScript + TailwindCSS + shadcn/ui + Axios consumindo diretamente o `openapi.json` estabilizado.
4. **Etapa 4 (QA Frontend):** validação visual ponta a ponta em desktop e mobile, acessibilidade por teclado/toque e testes práticos sob falha simulada de conexão.

---

## 2. Execução da Sprint

### 2.1 Linha do Tempo e Fluxo de Engenharia

A execução seguiu disciplina de branches temáticas, _Pull Requests_ revisados e rastreabilidade contínua nos arquivos `tasks.md` do OpenSpec entre **01/12/2026 e 04/12/2026**:

|      Data      | Etapa / Escopo                    | Entregas Principais no Repositório                                                                                                                                                                                                                                | Referência Git / PR                                    |
| :------------: | :-------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :----------------------------------------------------- |
| **01/12/2026** | Governança & OpenSpec             | Estruturação documental (`docs/`), inclusão dos artefatos PMBOK e criação das changes SDD `base-acesso-continuidade` e `modulo-participacao` (`proposal.md`, `design.md`, `specs/`, `tasks.md`).                                                                  | `04e8980`, `105cd72`, `43f868d` (PR `#1`)              |
| **01/12/2026** | Backend — Fundação (`1.2`)        | Inicialização do `backend/` com `uv`, FastAPI, SQLite em modo `WAL` + `busy_timeout`, `LocalInstitutionalAuthProvider` (Argon2 + JWT `HS256`), RBAC (`student` vs. `professor`), rotas `/auth/*` e `/sessions/*`, e CLI `seed_professor.py`.                      | `3a8c831`, `3995842`, `91148f9` (PRs `#2`, `#3`, `#5`) |
| **02/12/2026** | QA Backend — Fundação (`1.2`)     | Suíte adversarial de autenticação/RBAC (`test_security_adversarial.py`), validação de contrato OpenAPI e primeira exportação de `openapi.json` + `base-acesso-continuidade.md`.                                                                                   | `d1594ea` (PR `#6`)                                    |
| **02/12/2026** | Backend — Participação (`1.3`)    | Modelos `Question` e `Vote` (`UNIQUE(question_id, user_id)`), fronteira estrita `QuestionPublicResponse`, endpoints de dúvidas anônimas, toggle de voto único e transição de 3 estados (`aberta`, `visualizada`, `resolvida`).                                    | `0e9298c` (PR `#7`)                                    |
| **02/12/2026** | Documentação Geral                | Atualização do `README.md` raiz com instruções unificadas de execução e papéis da equipe Scrum.                                                                                                                                                                   | `1e324e8` (PR `#8`)                                    |
| **02/12/2026** | QA Backend — Participação (`1.3`) | Auditoria adversarial recursiva de privacidade/R2 em JSON e logs, testes concorrentes de votação (`ThreadPoolExecutor` + `Barrier`) e atualização final de `openapi.json` + `modulo-participacao.md` (**99 testes `pytest` passando**).                           | `ed143e9` (PRs `#9`, `#10`, `#11`)                     |
| **04/12/2026** | Frontend Completo (`1.2` + `1.3`) | Implementação integral de `frontend/` (React 19 + React-Router 8 + TypeScript + TailwindCSS 4 + Radix/shadcn + Axios), telas públicas, fluxos do estudante e do professor, polling leve de 8s, modo projetor com QR Code e suíte Vitest (**26 testes passando**). | `badcc41` (PRs `#12`, `#13`)                           |

### 2.2 Execução Técnica por Camada

#### A. Backend e Persistência (`backend/`)

- **Isolamento de Autenticação (`AuthProvider`):** implementada a interface abstrata `AuthProvider` com provedor local que restringe o autocadastro público exclusivamente ao domínio discente `@alunos.utfpr.edu.br` (fixando `role = student` no servidor e rejeitando campos extras via `extra="forbid"`), enquanto contas docentes (`@utfpr.edu.br`) são provisionadas via script administrativo `scripts/seed_professor.py`.
- **Sessões de Aula com Código Curto Sem Ambiguidade:** geração de `join_code` de 6 caracteres com alfabeto higienizado (sem `0/O` e `1/I/L` para evitar erros de leitura no projetor) e normalização tolerante na entrada do aluno.
- **Fronteira de Anonimato (Mitigação Técnica de R2):** embora `questions.author_id` e `votes.user_id` existam na camada ORM para integridade referencial e unicidade de voto, todos os endpoints retornam exclusivamente `QuestionPublicResponse` e `VoteToggleResponse`, calculando `has_voted` apenas para o usuário autenticado na requisição corrente.

#### B. QA Backend e Governança de Contratos (`backend/tests/` e `docs/contracts/api/`)

- Criadas **15 suítes de teste (`99` casos automatizados)** cobrindo testes unitários, fluxos de integração, matrizes adversariais de tokens JWT inválidos/expirados/`alg=none`, tentativas de escalonamento de privilégio (`403`), _mass assignment_ (`422`), isolamento entre sessões/professores, rajadas simultâneas de votos e varredura recursiva de chaves proibidas (`author_id`, `user_id`, `email`, `password_hash`, `voters`) tanto nos corpos HTTP quanto nos registros de log (`caplog`).
- Automatizada a sincronia entre `app.openapi()`, o arquivo versionado `docs/contracts/api/openapi.json` e os guias `base-acesso-continuidade.md` e `modulo-participacao.md` por meio de `test_openapi_contract.py`.

#### C. Frontend Responsivo e Resiliente (`frontend/`)

- **Cliente Axios Centralizado e Normalização de Erros:** `src/services/client/api.ts` e `errors.ts` padronizam _timeout_, anexam `Authorization: Bearer <token>`, traduzem erros `422` do Pydantic para mensagens em português associadas a cada campo (`fieldErrors`), diferenciam falhas `network`, `timeout` e `http` e emitem o evento `engajamento:unauthorized` para limpar sessões expiradas sem afetar tentativas de login.
- **Continuidade e Tolerância a Oscilações de Rede (`US02`, `US03`):**
  - `AuthProvider` restaura a sessão ao recarregar a página via `GET /api/v1/auth/me` e introduz um estado explícito `'offline'`: caso a rede caia durante o `F5`, o token **não** é descartado e a interface oferece botão de reconexão imediata.
  - `useSessionQuestions` executa _polling_ a cada `8000 ms`, pausa automaticamente quando a aba fica em segundo plano (`document.visibilityState`), cancela requisições sobrepostas com `AbortController` + contador de corrida (`requestIdRef`), aplica atualização otimista com _rollback_ em erro e mantém a lista já carregada visível com aviso discreto (`OfflineNotice`) se um ciclo falhar.
  - `AskQuestionForm` e `recent-session.ts` salvam o rascunho da dúvida em `sessionStorage` até a confirmação `201 Created` e memorizam a última aula acessada em `localStorage`.
- **Testes Automatizados de Interface:** 5 suítes em Vitest + Testing Library (**26 testes passando**) validando interceptors Axios, formatação de códigos/datas, ciclo de _polling_ com pausa em aba oculta, guards de rota (`student` vs. `professor`) e preservação de campos sob falha de conexão.

### 2.3 Acompanhamento da Execução no Trello

> **[ESPAÇO RESERVADO — QUADRO DO TRELLO (EXECUÇÃO / SPRINT CONCLUÍDA)]**
>
> _Insira aqui a captura de tela do quadro Kanban no Trello ao final da Sprint, evidenciando a movimentação dos cartões pelas colunas (`Backlog da Sprint` → `Em andamento` → `Em revisão / Testes` → `Concluído`)._
>
> - **Imagem sugerida:** `![Quadro Trello ao final da Sprint](./imagens/trello-execucao-sprint.png)`

---

## 3. Artefato Gerado

### 3.1 Arquitetura Integrada Entregue

O diagrama abaixo sintetiza os componentes reais implementados e conectados no monorepo ao término da Sprint:

```mermaid
flowchart LR
  subgraph Client["Frontend SPA (React 19 + TS + Vite)"]
    Pages["Rotas Lazy (/entrar, /cadastro, /aluno, /professor)"]
    Hooks["Hooks (AuthProvider + useSessionQuestions 8s)"]
    Axios["Axios Client + Interceptors + Error Normalizer"]
    Storage["Web Storage (JWT + Última Aula + Rascunho)"]
    Pages --> Hooks
    Hooks --> Axios
    Hooks --> Storage
  end

  subgraph Contract["Contrato Validado (docs/contracts/api)"]
    OpenAPI["openapi.json (11 endpoints REST)"]
  end

  subgraph Server["Backend API (FastAPI + Python 3.12 + uv)"]
    Routes["Rotas /api/v1 (health, auth, sessions, questions)"]
    Security["AuthProvider UTFPR + Argon2 + JWT + RBAC"]
    Schemas["Schemas Públicos (Fronteira R2 sem PII)"]
    Services["Services (Auth, Session, Question/Vote Toggle)"]
    ORM["SQLAlchemy 2.x Models (User, Session, Question, Vote)"]
    Routes --> Security
    Routes --> Schemas
    Routes --> Services
    Services --> ORM
  end

  subgraph DB["Persistência Local"]
    SQLite[("SQLite (Modo WAL + UNIQUE Vote)")]
  end

  Axios <-->|"JSON / HTTP Bearer JWT"| Routes
  Axios -.->|"Tipagem alinhada"| OpenAPI
  Routes -.->|"export_openapi.py"| OpenAPI
  ORM --> SQLite
```

### 3.2 Inventário Técnico dos Artefatos Construídos

#### 1. Especificações e Contratos (`docs/`)

- **Mudanças OpenSpec (`docs/openspec/changes/`):**
  - `base-acesso-continuidade/` — `proposal.md`, `design.md`, `tasks.md` e 3 especificações formais (`institutional-auth`, `classroom-sessions`, `web-access-resilience`).
  - `modulo-participacao/` — `proposal.md`, `design.md`, `tasks.md` e 3 especificações formais (`anonymous-questions`, `question-voting`, `question-status-feedback`).
- **Contratos HTTP/REST (`docs/contracts/api/`):**
  - `openapi.json` — Esquema OpenAPI 3.1 completo exportado diretamente da aplicação validada.
  - `base-acesso-continuidade.md` e `modulo-participacao.md` — Guias operacionais de endpoints, status codes, RBAC e regras de integração com _polling_.

#### 2. API Backend (`backend/`)

11 endpoints REST sob `/api/v1`, banco SQLite em modo `WAL` com 4 tabelas (`users`, `sessions`, `questions`, `votes`), 2 utilitários CLI (`seed_professor.py` e `export_openapi.py`) e 99 testes automatizados:

| Tag         | Método e Rota                                                        | Perfil Exigido        | Entrega Funcional                                                                       |
| :---------- | :------------------------------------------------------------------- | :-------------------- | :-------------------------------------------------------------------------------------- |
| `health`    | `GET /api/v1/health`                                                 | Público               | Monitoramento leve de disponibilidade do serviço.                                       |
| `auth`      | `POST /api/v1/auth/register`                                         | Público               | Autocadastro restrito a `@alunos.utfpr.edu.br` (`role=student`).                        |
| `auth`      | `POST /api/v1/auth/login`                                            | Público               | Login institucional (`@alunos.utfpr.edu.br` e `@utfpr.edu.br`) com emissão de JWT.      |
| `auth`      | `GET /api/v1/auth/me`                                                | Autenticado           | Restauração de perfil mínimo (`id`, `email`, `role`, `created_at`) sem `password_hash`. |
| `sessions`  | `POST /api/v1/sessions`                                              | `professor`           | Criação de sessão ativa com título (`3–150` chars) e `join_code` único de 6 caracteres. |
| `sessions`  | `GET /api/v1/sessions`                                               | `professor`           | Listagem das sessões criadas pelo próprio professor autenticado.                        |
| `sessions`  | `GET /api/v1/sessions/join/{join_code}`                              | Autenticado           | Entrada em sessão ativa via código curto (`404` se inexistente, `410` se encerrada).    |
| `sessions`  | `PATCH /api/v1/sessions/{session_id}/close`                          | `professor` (criador) | Encerramento idempotente da sessão (`is_active=false`, `closed_at`).                    |
| `questions` | `POST /api/v1/sessions/{session_id}/questions`                       | `student`             | Envio de dúvida anônima (`5–500` chars) em sessão ativa (`201`, sem dados pessoais).    |
| `questions` | `GET /api/v1/sessions/{session_id}/questions`                        | Autenticado           | Listagem anônima ordenada por `votes` ou `recent` e filtrável por `status`.             |
| `questions` | `POST /api/v1/sessions/{session_id}/questions/{question_id}/vote`    | `student`             | Alternância (_toggle_) de apoio único por estudante com contagem agregada.              |
| `questions` | `PATCH /api/v1/sessions/{session_id}/questions/{question_id}/status` | `professor` (criador) | Alteração do estado da dúvida entre `aberta`, `visualizada` e `resolvida`.              |

#### 3. Aplicação Web Frontend (`frontend/`)

SPA responsiva com carregamento sob demanda (_code-splitting_ via `lazy()`), totalizando 6 telas de negócio + rota `404`, componentes acessíveis (`aria-label`, `aria-pressed`, `aria-describedby`, atalho `Ctrl+Enter`, navegação por teclado) e 26 testes automatizados:

| Rota Frontend            | Perfil      | Papel na Experiência do Usuário                                                                                                                                                                                                                 |
| :----------------------- | :---------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `/entrar`                | Visitante   | Login institucional com preservação de campos e botão de nova tentativa em erro de rede.                                                                                                                                                        |
| `/cadastro`              | Visitante   | Cadastro discente com validação local/remota de `@alunos.utfpr.edu.br` e proteção contra duplo registro se apenas o login pós-cadastro falhar.                                                                                                  |
| `/aluno`                 | `student`   | Entrada por `join_code` normalizado (6 caracteres) + atalho rápido para a `"Última aula"` acessada.                                                                                                                                             |
| `/aluno/sessao/:codigo`  | `student`   | Formulário com aviso explícito de anonimato e rascunho salvo, lista ordenada por apoios/recência, voto otimista, badges de estado (ícone + cor + texto) e _polling_ de 8s.                                                                      |
| `/professor`             | `professor` | Criação rápida de sessão e listagem filtrada por abas (`em andamento` vs. `encerradas`) com contadores.                                                                                                                                         |
| `/professor/sessoes/:id` | `professor` | Painel de condução da aula: filtros por estado com contagem em tempo real, ação primária rápida (`Marcar como visualizada` / `Marcar como resolvida`) + menu de reversão, aba de código copiável e **Modo Projetor em tela cheia com QR Code**. |

### 3.3 Registros Visuais dos Artefatos Gerados

> **[ESPAÇO RESERVADO — CAPTURA DE TELA 1: CONTRATO INTERATIVO DO BACKEND (SWAGGER UI)]**
>
> _Insira aqui o print de `http://127.0.0.1:8000/docs` exibindo os grupos de endpoints `health`, `auth`, `sessions` e `questions`._
>
> - **Imagem sugerida:** `![Swagger UI da API FastAPI](./imagens/artefato-swagger-api.png)`

> **[ESPAÇO RESERVADO — CAPTURA DE TELA 2: TELAS DE LOGIN E CADASTRO INSTITUCIONAL]**
>
> _Insira aqui os prints das rotas `/entrar` e `/cadastro`, destacando a indicação explícita do domínio `@alunos.utfpr.edu.br`._
>
> - **Imagens sugeridas:**
>   - `![Tela de Login](./imagens/artefato-login.png)`
>   - `![Tela de Cadastro Discente](./imagens/artefato-cadastro.png)`

> **[ESPAÇO RESERVADO — CAPTURA DE TELA 3: EXPERIÊNCIA DO ESTUDANTE (DESKTOP E MOBILE)]**
>
> _Insira aqui os prints de `/aluno` (entrada por código + última aula) e `/aluno/sessao/:codigo` (caixa de dúvida com aviso `"Enviada sem seu nome. Ninguém vê quem perguntou, nem o professor."`, botões de apoio e estados `Aberta` / `Visualizada` / `Resolvida`), preferencialmente lado a lado em desktop (`1280px`) e smartphone (`375px`)._
>
> - **Imagens sugeridas:**
>   - `![Sessão do Estudante — Desktop](./imagens/artefato-estudante-desktop.png)`
>   - `![Sessão do Estudante — Mobile](./imagens/artefato-estudante-mobile.png)`

> **[ESPAÇO RESERVADO — CAPTURA DE TELA 4: PAINEL DO PROFESSOR E MODO PROJETOR COM QR CODE]**
>
> _Insira aqui os prints de `/professor` (criação e lista de sessões), `/professor/sessoes/:id` (fila ordenada por apoios, abas de filtro por estado e controles de transição) e do modal `ProjectorView` em tela cheia com código gigante + QR Code._
>
> - **Imagens sugeridas:**
>   - `![Painel da Sessão do Professor](./imagens/artefato-professor-sessao.png)`
>   - `![Modo Projetor com QR Code](./imagens/artefato-professor-projetor-qrcode.png)`

---

## 4. Resultado (Comparação e Dificuldades)

### 4.1 Comparação: Planejado vs. Executado

#### A. Cumprimento das User Stories da Sprint

| User Story                                                      | Meta Planejada na Sprint                                                                                                                | O que foi Efetivamente Entregue                                                                                                                                                                                                                                                 |                      Status na Sprint                      |
| :-------------------------------------------------------------- | :-------------------------------------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | :--------------------------------------------------------: |
| **US01** — Acesso com a infraestrutura disponível               | Acesso web moderno em PC e celular sem hardware dedicado, com suporte a teclado, mouse e toque.                                         | SPA responsiva com layouts fluidos, alvos de toque ampliados no mobile (`size-11` no voto, botões `h-11`), foco visível, atalhos de teclado (`Ctrl+Enter`, `Esc` no projetor) e atributos ARIA. _Pendente apenas registro formal das evidências visuais da tarefa `4.1`/`4.2`._ |   **Implementado (aguardando registro visual QA `4.x`)**   |
| **US02** — Uso com conexão limitada                             | Baixo consumo de dados (sem mídia pesada), respostas rápidas e aviso claro de sucesso ou falha de conexão.                              | Fluxo 100% textual, _lazy loading_ por rota (telas do aluno com `1,1` a `3,5 kB` gzip), _polling_ de 8s com pausa automática em aba oculta, `RequestErrorAlert` com botão `"Tentar novamente"` e `OfflineNotice` discreto.                                                      |   **Implementado (aguardando registro visual QA `4.x`)**   |
| **US03** — Persistência das participações                       | Preservar dúvidas/votos no banco durante a aula, manter visibilidade após `F5` e indicar envios não confirmados.                        | Persistência SQLite (`WAL`), restauração via `/auth/me` com modo `'offline'` que não descarta o token se a rede falhar no reload, estado `"Enviando…"` e rascunho salvo em `sessionStorage` até o `201`.                                                                        | **Implementado (com 1 nuance pós-encerramento — ver 4.2)** |
| **US04** — Envio simples e anônimo de dúvidas                   | Ação direta de envio, aviso claro de anonimato antes de publicar e ausência total de identificadores pessoais.                          | Caixa direta com aviso permanente com ícone `EyeOff` antes do botão de envio; DTOs do backend auditados recursivamente por testes adversariais garantindo zero vazamento de identidade.                                                                                         |                       **Concluído**                        |
| **US05** — Priorização coletiva por votação                     | Apoio simples por votação única, total visível ao docente, ordenação por relevância e sigilo de quem votou.                             | Endpoint `POST /vote` com _toggle_ protegido por constraint `UNIQUE`, atualização otimista no frontend, ordenação padrão por apoios (`votes_count DESC`) e ausência completa de lista de votantes.                                                                              |                       **Concluído**                        |
| **US07** — Estado da dúvida e feedback                          | Estados compreensíveis (`aberta`, `visualizada`, `resolvida`), alteráveis pelo docente e visíveis aos alunos com ícones/rótulos claros. | Controle rápido no painel do professor (ação primária contextual + menu de reversão), propagação via _polling_ + botão manual `"Atualizar"` e badges combinando ícone distinto + cor + rótulo textual.                                                                          |                       **Concluído**                        |
| **US10** _(recorte MVP)_ — Participação inclusiva e privacidade | Participar perguntando ou apoiando, sem exposição pública, coleta mínima e sem atribuição automática de nota.                           | Coleta restrita a e-mail institucional + hash Argon2; participação totalmente desvinculada de identidade pública e sem qualquer mecanismo de pontuação ou nota acadêmica. _(Regras/termos detalhados de uso previstos no pacote `1.5.3`)._                                      |               **Atendido no escopo do MVP**                |

#### B. Métricas Consolidadas de Execução SDD (OpenSpec) e Qualidade

| Indicador                                                                 | Planejado |     Executado      | Observação                                                                                                               |
| :------------------------------------------------------------------------ | :-------: | :----------------: | :----------------------------------------------------------------------------------------------------------------------- |
| **Tarefas OpenSpec — Backend (`1.1` a `1.5` × 2 changes)**                |    10     |  **10 (`100%`)**   | Todos os modelos, serviços e 11 endpoints entregues.                                                                     |
| **Tarefas OpenSpec — QA Backend & Contratos (`2.1` a `2.2` × 2 changes)** |     4     |   **4 (`100%`)**   | `99` testes `pytest` passando e `openapi.json` sincronizado.                                                             |
| **Tarefas OpenSpec — Frontend (`3.1` a `3.4` × 2 changes)**               |     8     |   **8 (`100%`)**   | Todas as 6 rotas, _polling_, Axios, `typecheck`, build e `26` testes `Vitest` passando.                                  |
| **Tarefas OpenSpec — QA Frontend Visual/E2E (`4.1` a `4.2` × 2 changes)** |     4     | **0 (`Pendente`)** | Código pronto; falta executar o roteiro manual integrado (2 perfis simultâneos em `375px`/`1280px`) e anexar evidências. |
| **Total Geral de Tarefas da Sprint (`tasks.md`)**                         |  **26**   |  **22 (`84,6%`)**  | `100%` da implementação de software concluída.                                                                           |

#### C. Incrementos de Valor Entregues Além do Mínimo Planejado

Durante a implementação do frontend, foram incorporadas melhorias leves de usabilidade altamente aderentes ao contexto real de sala de aula sem inflar o escopo do backend:

1. **Modo Projetor com QR Code (`ProjectorView` e `JoinCodeTab`):** exibição do `join_code` em tipografia gigante em tela cheia ao lado de um QR Code gerado localmente no navegador, permitindo que estudantes entrem na sessão apontando a câmera do celular (inspirado em ferramentas como Slido/Mentimeter).
2. **Persistência Local de Rascunho e Última Aula (`questionDraft` e `recentSession`):** evita perda do texto digitado mesmo se o navegador do celular recarregar a aba antes do envio, além de oferecer reconexão em 1 toque à última aula acessada.
3. **Proteção contra Duplo Cadastro em Rede Instável (`RegisterPage`):** se o `POST /auth/register` tiver sucesso mas o `POST /auth/login` subsequente falhar por oscilação de Wi-Fi, clicar em `"Tentar novamente"` executa apenas o login, evitando erro `409 Conflict` de e-mail já cadastrado.

### 4.2 Dificuldades Encontradas e Lições Aprendidas

1. **Nuance de Contrato no Encerramento de Sessão (`409 Conflict` vs. `410 Gone` na visão do estudante):**
   - _Dificuldade:_ Quando o professor encerra uma sessão enquanto o estudante já está com a tela aberta, tentativas de enviar dúvida ou votar retornam `409`, e o frontend transiciona suavemente para um modo somente leitura (mantendo a lista de dúvidas acessível via `GET /questions`). Contudo, como a rota do aluno na URL usa `:joinCode` (`/aluno/sessao/:codigo`), se o estudante recarregar a página (`F5`) _após_ o encerramento, a chamada inicial `GET /api/v1/sessions/join/{join_code}` responde `410 Gone` sem retornar o `session_id`, fazendo a tela exibir o estado vazio de `"Sessão encerrada"` em vez do histórico somente leitura (já o professor mantém leitura pós-reload pois consulta `GET /api/v1/sessions`).
   - _Aprendizado / Encaminhamento:_ A fronteira estrita do contrato tornou esse comportamento previsível e seguro, mas caso a validação com usuários na Fase `1.6` indique necessidade de consulta pós-aula pelo aluno após `F5`, basta permitir leitura de metadados básicos da sessão encerrada ou persistir o `session_id` no `recentSession`.

2. **Condições de Corrida em Cliques Simultâneos de Desfazer Voto (SQLite + SQLAlchemy ORM):**
   - _Dificuldade:_ Nos testes adversariais concorrentes (`ThreadPoolExecutor` com `Barrier` disparando requisições paralelas idênticas do mesmo estudante), a inserção concorrente de votos foi perfeitamente contida pela constraint `UNIQUE(question_id, user_id)` com `IntegrityError` tratado. Já na remoção simultânea de um voto existente, duas threads podiam carregar a mesma linha ORM antes do `DELETE`, gerando um aviso `SAWarning` (`expected to delete 1 row(s); 0 were matched`), embora a API mantivesse consistência no banco e respondesse `200 OK` sem erro `500`.
   - _Aprendizado / Encaminhamento:_ Demonstrou o valor de testes adversariais multithread antes da validação em sala; pode ser refinado futuramente com `DELETE ... WHERE` direto via SQLAlchemy Core verificando `rowcount`.

3. **Restrições de Loopback em Ambiente Windows Sandboxed durante Testes de Integração:**
   - _Dificuldade:_ Durante a verificação automatizada em Windows, testes unitários puros executavam em milissegundos, mas testes de integração com `TestClient` do FastAPI/Starlette travavam dentro de ambientes com bloqueio de _sockets_ locais, pois o `BlockingPortal` do AnyIO instancia um `socketpair()` de loopback no `ProactorEventLoop`.
   - _Tratamento:_ Diagnosticada a causa na camada de transporte local e separada a execução entre testes unitários isolados e execução completa da suíte `pytest` com permissão de loopback local (`15,28s` para os 99 testes).

4. **Equilíbrio entre Code-Splitting por Rota e Tamanho do Vendor Chunk Base:**
   - _Dificuldade:_ Embora todas as páginas tenham sido separadas com `lazy()` (resultando em chunks de rota extremamente pequenos, de `1,1 kB` a `3,5 kB` gzip para os estudantes e isolando a biblioteca `qrcode` apenas na sessão do professor), o bundle compartilhado inicial (`index.js`, contendo React 19, React-Router 8, Axios e Sonner) atingiu `551,46 kB` minificado (`177,71 kB` gzip), acionando o alerta padrão de `500 kB` do Vite.
   - _Aprendizado / Encaminhamento:_ Para redes móveis 3G/Wi-Fi congestionado (US02), `~178 kB` gzip no primeiro acesso com cache subsequente já é viável, mas pode ser otimizado na próxima iteração configurando `codeSplitting` / `manualChunks` no Vite para separar `react-router` e `axios` do núcleo do React.

5. **Coordenação Assíncrona entre Desenvolvimento Backend e Frontend:**
   - _Desafio e Resultado Positivo:_ Como o backend e o frontend foram implementados em momentos distintos por dois desenvolvedores diferentes, havia risco elevado de incompatibilidade de payloads, códigos de erro HTTP e nomes de campos (Risco `R5`). A decisão de exportar e testar `docs/contracts/api/openapi.json` + guias Markdown _antes_ do início do frontend eliminou completamente conflitos de integração: o frontend consumiu todos os 11 endpoints reais sem nenhuma alteração corretiva necessária no backend.
